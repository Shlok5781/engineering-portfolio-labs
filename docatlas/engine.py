"""Local document search, reciprocal-rank fusion and optional Ollama answer generation."""
import re,math,time,json,urllib.request
from collections import Counter
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize

def tokens(s):return re.findall(r'[a-z0-9]+',s.lower())
DOCS={
'networking':'HTTP requests contain a method, path and headers. A reverse proxy forwards requests to backend services. A 429 status indicates rate limiting. Exponential backoff with jitter reduces synchronized retries.',
'databases':'PostgreSQL indexes speed up selective queries but add write and storage overhead. A B-tree index supports equality and range predicates. Transactions use atomicity, consistency, isolation and durability.',
'caching':'Redis stores frequently requested values in memory. Time to live (TTL) expires stale cached entries. Cache-aside reads the database on a miss and then populates the cache. Invalidation must track updates.',
'streaming':'Kafka partitions preserve order within a partition. Consumer groups distribute partitions across workers. Offsets identify consumer progress. Event-time watermarks bound the state needed for late events.',
'ml':'Precision is true positives divided by predicted positives. Recall is true positives divided by actual positives. F1 combines precision and recall as their harmonic mean. Separate training and test sets reduce leakage.',
'geometry':'RANSAC fits a model by repeatedly sampling minimal subsets and counting inliers. DBSCAN groups dense neighbors and identifies noise. Voxel downsampling reduces the number of points before clustering.',
'retrieval':'BM25 ranks passages using term frequency, inverse document frequency and document length. Dense embeddings encode text into vectors. Reciprocal rank fusion combines rankings without requiring comparable scores.',
'deployment':'Docker packages application dependencies in an image. Containers provide process isolation and run from images. A health check detects unhealthy services. Continuous integration runs tests on commits.',
'security':'SQL injection occurs when untrusted input becomes executable SQL. Parameterized queries separate data from code. Authentication verifies identity; authorization controls permitted actions.',
'performance':'The p95 latency is the value at or below which 95 percent of observations fall. Throughput measures completed requests per unit of time. A load test measures behavior under controlled concurrency.'
}
QUESTIONS=[
('What response code indicates too many requests?','networking'),('How can synchronized retry storms be reduced?','networking'),
('Which index works for range predicates?','databases'),('What guarantees are abbreviated ACID?','databases'),
('How does cache aside handle a miss?','caching'),('What expires stale cached values?','caching'),
('What identifies progress of a consumer?','streaming'),('How can we bound state for late events?','streaming'),
('How is precision computed?','ml'),('Which metric combines recall and precision?','ml'),
('Which method fits a plane using sampled subsets?','geometry'),('How can point count be reduced before grouping?','geometry'),
('How do we combine ranked search outputs?','retrieval'),('Which algorithm uses term frequency?','retrieval'),
('What packages dependencies in an image?','deployment'),('What automatically runs tests on commits?','deployment'),
('How can SQL injection be prevented?','security'),('What is the difference between authentication and authorization?','security'),
('What does p95 mean?','performance'),('What is completed requests per unit time?','performance')]

class Index:
    def __init__(self,docs):
        self.docs=dict(docs);self.ids=list(docs)
        self.counts=[Counter(tokens(t)) for t in docs.values()]
        self.length=np.array([sum(x.values()) for x in self.counts]);self.avg=max(self.length.mean(),1)
        self.df=Counter(word for c in self.counts for word in c)
        self.vec=TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True)
        x=self.vec.fit_transform(list(docs.values()))
        self.svd=TruncatedSVD(n_components=max(1,min(32,x.shape[0]-1,x.shape[1]-1)),random_state=2)
        self.emb=normalize(self.svd.fit_transform(x))
    def rank(self,query,mode='hybrid'):
        q=tokens(query);n=len(self.ids)
        lexical=np.zeros(n)
        for i,c in enumerate(self.counts):
            for term in set(q):
                freq=c[term];df=self.df[term]
                if freq:lexical[i]+=math.log(1+(n-df+.5)/(df+.5))*freq*2.5/(freq+1.5*(.25+.75*self.length[i]/self.avg))
        dense=(self.emb@normalize(self.svd.transform(self.vec.transform([query])))[0])
        a=np.argsort(-lexical,kind='stable');b=np.argsort(-dense,kind='stable')
        if mode=='bm25':score=lexical;order=a
        elif mode=='dense':score=dense;order=b
        elif mode=='hybrid':
            score=np.zeros(n)
            for ranks in (a,b):
                for i,j in enumerate(ranks):score[j]+=1/(60+i+1)
            order=np.argsort(-score,kind='stable')
        else:raise ValueError('Unknown retrieval mode')
        return [{'id':self.ids[i],'score':float(score[i]),'text':self.docs[self.ids[i]]} for i in order]
    def search(self,q,mode='hybrid',k=3):return self.rank(q,mode)[:k]

def evaluate(index,questions=QUESTIONS):
    rows=[]
    for mode in ['bm25','dense','hybrid']:
        hits=[];reciprocal=[];t=[]
        for q,expected in questions:
            start=time.perf_counter();res=index.search(q,mode,3);t.append((time.perf_counter()-start)*1000)
            ranks=[r['id'] for r in res];hits.append(expected in ranks);reciprocal.append(1/(ranks.index(expected)+1) if expected in ranks else 0.)
        rows.append({'mode':mode,'questions':len(questions),'recall_at_3':round(float(np.mean(hits)),3),'mrr_at_3':round(float(np.mean(reciprocal)),3),'median_ms':round(float(np.median(t)),3)})
    return rows

def answer(question,passages,model='qwen2.5:1.5b'):
    context='\n'.join(f"[{p['id']}] {p['text']}" for p in passages)
    req=urllib.request.Request('http://localhost:11434/api/generate',data=json.dumps({'model':model,'prompt':f'Answer only from these passages. Cite passage IDs. If insufficient, say so.\n{context}\nQuestion: {question}','stream':False}).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=60) as response:return json.load(response)['response']
