import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'database', 'papers.db')

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def create_tables(conn):
    conn.executescript('''
        DROP TABLE IF EXISTS relevance_judgments;
        DROP TABLE IF EXISTS queries;
        DROP TABLE IF EXISTS papers;

        CREATE TABLE papers (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            title     TEXT NOT NULL,
            authors   TEXT NOT NULL,
            year      INTEGER NOT NULL,
            journal   TEXT NOT NULL,
            abstract  TEXT NOT NULL,
            keywords  TEXT NOT NULL,
            category  TEXT NOT NULL,
            citations INTEGER DEFAULT 0
        );

        CREATE TABLE queries (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            query_text TEXT NOT NULL
        );

        CREATE TABLE relevance_judgments (
            query_id  INTEGER NOT NULL,
            paper_id  INTEGER NOT NULL,
            relevant  INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (query_id, paper_id),
            FOREIGN KEY (query_id) REFERENCES queries(id),
            FOREIGN KEY (paper_id) REFERENCES papers(id)
        );
    ''')
    conn.commit()
    print("Tables created.")

PAPERS = [
    # --- Machine Learning (1-10) ---
    ("Attention Is All You Need",
     "Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J.",
     2017, "NeurIPS",
     "We propose the Transformer, a model architecture based solely on attention mechanisms. "
     "The Transformer achieves state-of-the-art results on machine translation tasks. "
     "It is highly parallelizable and requires significantly less training time.",
     "transformer,attention mechanism,neural network,sequence modelling,deep learning",
     "Machine Learning", 45231),

    ("Deep Residual Learning for Image Recognition",
     "He, K., Zhang, X., Ren, S., Sun, J.",
     2016, "CVPR",
     "We present a residual learning framework to ease training of deep neural networks. "
     "Residual networks are easier to optimize and gain accuracy with increased depth. "
     "Our 152-layer network won first place in the ILSVRC 2015 classification task.",
     "residual network,deep learning,image recognition,neural network,skip connections",
     "Machine Learning", 62100),

    ("Adam: A Method for Stochastic Optimization",
     "Kingma, D., Ba, J.",
     2015, "ICLR",
     "We introduce Adam, an algorithm for first-order gradient-based optimization of stochastic objectives. "
     "Adam combines the advantages of AdaGrad and RMSProp. "
     "The method is computationally efficient and well-suited for large-scale problems.",
     "optimization,stochastic gradient descent,adam,learning rate,neural network",
     "Machine Learning", 58900),

    ("Dropout: A Simple Way to Prevent Neural Networks from Overfitting",
     "Srivastava, N., Hinton, G., Krizhevsky, A., Sutskever, I.",
     2014, "JMLR",
     "We introduce dropout, a technique for preventing overfitting in neural networks. "
     "During training, randomly selected neurons are ignored, reducing co-adaptation. "
     "Dropout significantly improves performance on supervised learning tasks.",
     "dropout,regularization,neural network,overfitting,deep learning",
     "Machine Learning", 29400),

    ("Generative Adversarial Nets",
     "Goodfellow, I., Pouget-Abadie, J., Mirza, M., Xu, B.",
     2014, "NeurIPS",
     "We propose a generative model framework in which two neural networks compete. "
     "A generative network learns to produce realistic data while a discriminative network learns to distinguish real from fake. "
     "This adversarial process leads to high-quality generative models.",
     "generative adversarial network,GAN,deep learning,generative model,unsupervised",
     "Machine Learning", 38700),

    ("Random Forests",
     "Breiman, L.",
     2001, "Machine Learning Journal",
     "Random forests are an ensemble learning method for classification and regression. "
     "They operate by constructing multiple decision trees at training time. "
     "The method outputs the class that is the mode of the individual trees.",
     "random forest,ensemble learning,decision tree,classification,bagging",
     "Machine Learning", 47200),

    ("Support Vector Machines",
     "Cortes, C., Vapnik, V.",
     1995, "Machine Learning Journal",
     "We present a new learning method for two-group classification problems. "
     "The method maps input vectors into a high-dimensional feature space. "
     "An optimal separating hyperplane is constructed in this space.",
     "support vector machine,SVM,classification,kernel,margin",
     "Machine Learning", 51300),

    ("XGBoost: A Scalable Tree Boosting System",
     "Chen, T., Guestrin, C.",
     2016, "ACM KDD",
     "We describe a scalable end-to-end tree boosting system called XGBoost. "
     "The system achieves state-of-the-art results on many machine learning challenges. "
     "We propose a novel sparsity-aware algorithm for sparse data.",
     "xgboost,gradient boosting,decision tree,ensemble,scalable",
     "Machine Learning", 19800),

    ("Batch Normalization: Accelerating Deep Network Training",
     "Ioffe, S., Szegedy, C.",
     2015, "ICML",
     "We propose batch normalization to address internal covariate shift in deep networks. "
     "The method normalizes layer inputs as a step in the model optimization. "
     "Batch normalization allows much higher learning rates and acts as a regularizer.",
     "batch normalization,deep learning,training,covariate shift,regularization",
     "Machine Learning", 31500),

    ("A Unified Approach to Interpreting Model Predictions",
     "Lundberg, S., Lee, S.",
     2017, "NeurIPS",
     "We present SHAP, a unified framework for interpreting predictions of machine learning models. "
     "SHAP assigns each feature an importance value for a particular prediction. "
     "The method connects game theory with local explanations.",
     "SHAP,model interpretability,explainability,feature importance,machine learning",
     "Machine Learning", 12300),
]

PAPERS += [
    # --- NLP (11-20) ---
    ("BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding",
     "Devlin, J., Chang, M., Lee, K., Toutanova, K.",
     2019, "NAACL",
     "We introduce BERT, a new language representation model based on Transformers. "
     "BERT is pre-trained on unlabeled text using masked language modelling. "
     "It achieves state-of-the-art results on eleven NLP tasks.",
     "BERT,language model,pre-training,transformer,NLP,text classification",
     "NLP", 41200),

    ("Get To The Point: Summarization with Pointer-Generator Networks",
     "See, A., Liu, P., Manning, C.",
     2017, "ACL",
     "We propose a sequence-to-sequence model with attention for abstractive text summarization. "
     "A pointer network allows copying words from the source text. "
     "The model reduces factual errors and handles out-of-vocabulary words.",
     "text summarization,pointer network,sequence to sequence,abstractive summarization,NLP",
     "NLP", 5400),

    ("Neural Machine Translation by Jointly Learning to Align and Translate",
     "Bahdanau, D., Cho, K., Bengio, Y.",
     2015, "ICLR",
     "We propose an attention mechanism for neural machine translation. "
     "The model learns to align and translate simultaneously. "
     "Attention allows the model to focus on relevant parts of the source sentence.",
     "neural machine translation,attention,alignment,sequence to sequence,NLP",
     "NLP", 22100),

    ("GPT-3: Language Models are Few-Shot Learners",
     "Brown, T., Mann, B., Ryder, N., Subbiah, M.",
     2020, "NeurIPS",
     "We train GPT-3, an autoregressive language model with 175 billion parameters. "
     "GPT-3 achieves strong performance on many NLP tasks in a few-shot setting. "
     "The model demonstrates emergent abilities not seen in smaller models.",
     "GPT-3,language model,few-shot learning,NLP,large language model",
     "NLP", 18700),

    ("Word2Vec: Efficient Estimation of Word Representations in Vector Space",
     "Mikolov, T., Chen, K., Corrado, G., Dean, J.",
     2013, "ICLR",
     "We propose two model architectures for learning word representations from large text corpora. "
     "The resulting word vectors capture linguistic regularities. "
     "Semantic relationships are preserved in the vector space.",
     "word2vec,word embeddings,NLP,distributed representations,skip-gram",
     "NLP", 33800),

    ("GloVe: Global Vectors for Word Representation",
     "Pennington, J., Socher, R., Manning, C.",
     2014, "EMNLP",
     "We present GloVe, an unsupervised learning algorithm for word vector representations. "
     "The model leverages global word co-occurrence statistics. "
     "GloVe outperforms other word vectors on word analogy and named entity recognition.",
     "GloVe,word embeddings,NLP,co-occurrence,word representation",
     "NLP", 21600),

    ("Sequence to Sequence Learning with Neural Networks",
     "Sutskever, I., Vinyals, O., Le, Q.",
     2014, "NeurIPS",
     "We introduce a general end-to-end sequence learning approach using LSTMs. "
     "An encoder LSTM maps the input to a fixed-length vector representation. "
     "A decoder LSTM generates the output sequence from this representation.",
     "sequence to sequence,LSTM,neural machine translation,encoder decoder,NLP",
     "NLP", 24300),

    ("RoBERTa: A Robustly Optimized BERT Pretraining Approach",
     "Liu, Y., Ott, M., Goyal, N., Du, J.",
     2019, "arXiv",
     "We present RoBERTa, an improved recipe for training BERT models. "
     "Key improvements include dynamic masking and larger batch sizes. "
     "RoBERTa matches or exceeds state-of-the-art on GLUE, SQuAD, and RACE.",
     "RoBERTa,BERT,language model,pre-training,NLP,fine-tuning",
     "NLP", 14200),

    ("ELMo: Deep Contextualized Word Representations",
     "Peters, M., Neumann, M., Iyyer, M., Gardner, M.",
     2018, "NAACL",
     "We introduce ELMo, a new type of deep contextualized word representation. "
     "ELMo representations are learned from a biLSTM trained on a language modelling objective. "
     "They improve performance across a broad range of NLP tasks.",
     "ELMo,word embeddings,contextual representations,biLSTM,NLP",
     "NLP", 9800),

    ("A Survey of Text Summarization Techniques",
     "Nenkova, A., McKeown, K.",
     2012, "Mining Text Data",
     "This survey reviews extractive and abstractive approaches to automatic text summarization. "
     "We compare single-document and multi-document summarization methods. "
     "Evaluation approaches including ROUGE are discussed in detail.",
     "text summarization,survey,extractive,abstractive,NLP,ROUGE",
     "NLP", 3200),
]

PAPERS += [
    # --- Databases (21-30) ---
    ("The R-Tree: A Dynamic Index Structure for Spatial Searching",
     "Guttman, A.",
     1984, "ACM SIGMOD",
     "We present the R-tree, a dynamic index structure for multidimensional data. "
     "The structure supports search, insertion, and deletion efficiently. "
     "It is well suited for spatial database applications.",
     "R-tree,spatial indexing,database,multidimensional,query optimization",
     "Databases", 11200),

    ("B-Tree Indexes and Database Performance",
     "Comer, D.",
     1979, "ACM Computing Surveys",
     "This paper surveys the ubiquitous B-tree data structure and its use in database indexing. "
     "We analyse the performance of B-tree operations including insertion, deletion, and search. "
     "Variants such as B+ trees are compared for database workloads.",
     "B-tree,database indexing,data structures,search,performance",
     "Databases", 8900),

    ("MapReduce: Simplified Data Processing on Large Clusters",
     "Dean, J., Ghemawat, S.",
     2004, "OSDI",
     "We describe MapReduce, a programming model for processing large datasets. "
     "Users specify a map function and a reduce function. "
     "The system automatically handles distribution, fault tolerance, and load balancing.",
     "MapReduce,distributed computing,large scale,data processing,Hadoop",
     "Databases", 18600),

    ("Dynamo: Amazon's Highly Available Key-Value Store",
     "DeCandia, G., Hastorun, D., Jampani, M.",
     2007, "SOSP",
     "We present Dynamo, a highly available key-value storage system at Amazon. "
     "Dynamo uses consistent hashing, versioning, and quorum-based replication. "
     "It provides always-on availability with eventual consistency.",
     "distributed database,key-value store,consistency,replication,NoSQL",
     "Databases", 9300),

    ("Bigtable: A Distributed Storage System for Structured Data",
     "Chang, F., Dean, J., Ghemawat, S., Hsieh, W.",
     2006, "OSDI",
     "Bigtable is a distributed storage system for structured data at Google. "
     "It supports a flexible, high-performance data model. "
     "Bigtable has been deployed across more than sixty Google products.",
     "Bigtable,distributed storage,NoSQL,Google,structured data",
     "Databases", 10700),

    ("Query Optimization in Database Systems",
     "Ioannidis, Y.",
     1996, "ACM Computing Surveys",
     "This survey covers the core techniques used in relational query optimization. "
     "We examine cost estimation, plan enumeration, and physical operator selection. "
     "Heuristic and exhaustive search strategies are compared.",
     "query optimization,database,relational algebra,cost estimation,indexing",
     "Databases", 4100),

    ("PostgreSQL: An Open-Source Object-Relational Database System",
     "Stonebraker, M., Kemnitz, G.",
     1991, "IEEE Data Engineering",
     "We describe the POSTGRES database management system and its object-relational model. "
     "The system supports complex types, inheritance, and user-defined functions. "
     "PostgreSQL has become one of the most widely used open-source databases.",
     "PostgreSQL,relational database,object-relational,SQL,open source",
     "Databases", 5600),

    ("Column-Stores vs Row-Stores: How Different Are They Really?",
     "Abadi, D., Madden, S., Hachem, N.",
     2008, "ACM SIGMOD",
     "We compare column-store and row-store database architectures on analytical workloads. "
     "Column stores compress data more effectively and exploit late materialisation. "
     "The results show significant performance differences on OLAP queries.",
     "column store,row store,OLAP,database performance,compression",
     "Databases", 3700),

    ("Hashing Methods for Database Indexing",
     "Fagin, R., Nievergelt, J., Pippenger, N.",
     1979, "ACM Transactions on Database Systems",
     "We present extendible hashing, a dynamic hashing scheme for database indexing. "
     "The directory doubles in size as needed, avoiding full rehashing. "
     "The method supports efficient insertions, deletions, and range queries.",
     "hashing,database indexing,extendible hashing,dynamic hashing,search",
     "Databases", 2900),

    ("Spark SQL: Relational Data Processing in Spark",
     "Armbrust, M., Xin, R., Lian, C., Huai, Y.",
     2015, "ACM SIGMOD",
     "We present Spark SQL, a module for structured data processing in Apache Spark. "
     "It integrates relational processing with Spark's functional programming API. "
     "The DataFrame API provides schema-aware data manipulation at scale.",
     "Spark SQL,Apache Spark,distributed query,DataFrame,big data",
     "Databases", 7200),
]

PAPERS += [
    # --- Computer Vision (31-40) ---
    ("ImageNet Large Scale Visual Recognition Challenge",
     "Russakovsky, O., Deng, J., Su, H., Krause, J.",
     2015, "IJCV",
     "We describe the ImageNet Large Scale Visual Recognition Challenge (ILSVRC). "
     "The dataset contains over a million labelled images across 1000 categories. "
     "It has driven significant advances in image classification and object detection.",
     "ImageNet,image classification,benchmark,deep learning,convolutional neural network",
     "Computer Vision", 41500),

    ("You Only Look Once: Unified Real-Time Object Detection",
     "Redmon, J., Divvala, S., Girshick, R., Farhadi, A.",
     2016, "CVPR",
     "We present YOLO, a new approach to object detection as a regression problem. "
     "A single neural network predicts bounding boxes and class probabilities directly. "
     "YOLO is extremely fast, processing images in real time.",
     "YOLO,object detection,real-time,convolutional neural network,bounding box",
     "Computer Vision", 28900),

    ("Faster R-CNN: Towards Real-Time Object Detection with Region Proposal Networks",
     "Ren, S., He, K., Girshick, R., Sun, J.",
     2015, "NeurIPS",
     "We introduce a Region Proposal Network that shares full-image convolutional features. "
     "Faster R-CNN achieves near real-time rates for object detection. "
     "The network is trained end-to-end for both proposal and detection tasks.",
     "Faster R-CNN,object detection,region proposal network,convolutional neural network,deep learning",
     "Computer Vision", 31200),

    ("U-Net: Convolutional Networks for Biomedical Image Segmentation",
     "Ronneberger, O., Fischer, P., Brox, T.",
     2015, "MICCAI",
     "We present U-Net, a convolutional network architecture for image segmentation. "
     "The architecture uses an encoder-decoder structure with skip connections. "
     "U-Net achieves excellent performance on biomedical image segmentation tasks.",
     "U-Net,image segmentation,biomedical,encoder decoder,convolutional neural network",
     "Computer Vision", 22600),

    ("Deep Learning for Image Classification: A Survey",
     "Rawat, W., Wang, Z.",
     2017, "Neural Computation",
     "This survey reviews deep learning methods for image classification. "
     "We cover convolutional neural networks, pooling strategies, and activation functions. "
     "Performance on benchmark datasets such as CIFAR and ImageNet is compared.",
     "image classification,deep learning,CNN,survey,benchmark",
     "Computer Vision", 6100),

    ("Feature Pyramid Networks for Object Detection",
     "Lin, T., Dollar, P., Girshick, R., He, K.",
     2017, "CVPR",
     "We present Feature Pyramid Networks (FPN) for multi-scale object detection. "
     "FPN builds a feature pyramid with high-level semantics at all scales. "
     "The method significantly improves detection accuracy across object sizes.",
     "feature pyramid network,object detection,multi-scale,convolutional neural network,CVPR",
     "Computer Vision", 17400),

    ("Generative Adversarial Networks for Image Synthesis",
     "Karras, T., Laine, S., Aila, T.",
     2019, "CVPR",
     "We propose StyleGAN, a generator architecture for high-resolution image synthesis. "
     "The style-based approach provides intuitive control over image attributes. "
     "StyleGAN produces photorealistic facial images of unprecedented quality.",
     "StyleGAN,image synthesis,GAN,style transfer,computer vision",
     "Computer Vision", 9800),

    ("An Image is Worth 16x16 Words: Transformers for Image Recognition",
     "Dosovitskiy, A., Beyer, L., Kolesnikov, A.",
     2021, "ICLR",
     "We apply a pure transformer to sequences of image patches for image classification. "
     "The Vision Transformer (ViT) attains excellent results on ImageNet benchmarks. "
     "Large-scale pre-training enables ViT to outperform CNN baselines.",
     "Vision Transformer,ViT,image classification,attention,deep learning",
     "Computer Vision", 13700),

    ("Semantic Image Segmentation with Deep Convolutional Nets",
     "Chen, L., Papandreou, G., Kokkinos, I., Murphy, K.",
     2015, "ICLR",
     "We combine deep convolutional neural networks with fully connected CRFs for segmentation. "
     "Atrous convolution increases the field of view of the network. "
     "The DeepLab system achieves state-of-the-art results on PASCAL VOC.",
     "semantic segmentation,DeepLab,CNN,CRF,computer vision",
     "Computer Vision", 14300),

    ("Optical Flow Estimation with Convolutional Neural Networks",
     "Dosovitskiy, A., Fischer, P., Ilg, E., Hausser, P.",
     2015, "ICCV",
     "We present FlowNet, a deep network trained end-to-end for optical flow estimation. "
     "A synthetic dataset of flying chairs is used for training. "
     "The network produces competitive results at frame rates beyond previous methods.",
     "optical flow,convolutional neural network,FlowNet,motion estimation,computer vision",
     "Computer Vision", 7600),
]

PAPERS += [
    # --- Algorithms (41-50) ---
    ("Introsort: Practical Improvements to Quicksort",
     "Musser, D.",
     1997, "Software: Practice and Experience",
     "We present Introsort, a hybrid sorting algorithm combining quicksort and heapsort. "
     "Introsort switches to heapsort when recursion depth exceeds a threshold. "
     "The algorithm guarantees O(n log n) worst-case performance.",
     "sorting algorithm,introsort,quicksort,heapsort,complexity",
     "Algorithms", 1800),

    ("A* Search Algorithm: A Formal Analysis",
     "Hart, P., Nilsson, N., Raphael, B.",
     1968, "IEEE Transactions on Systems Science",
     "We present A*, a heuristic search algorithm for graph traversal. "
     "A* uses a heuristic function to estimate the cost to reach the goal. "
     "The algorithm is both complete and optimal under admissible heuristics.",
     "A* search,heuristic search,graph traversal,shortest path,algorithms",
     "Algorithms", 12400),

    ("Dijkstra's Algorithm for Shortest Paths in Graphs",
     "Dijkstra, E.",
     1959, "Numerische Mathematik",
     "We describe an algorithm for finding shortest paths in a weighted graph. "
     "The algorithm selects the unvisited node with the smallest tentative distance. "
     "It runs in O((V + E) log V) time with a priority queue.",
     "Dijkstra,shortest path,graph algorithm,priority queue,complexity",
     "Algorithms", 15600),

    ("Efficient Algorithms for Sorting and Searching",
     "Knuth, D.",
     1973, "The Art of Computer Programming",
     "We cover fundamental algorithms for sorting and searching large collections. "
     "Analysis of algorithms including mergesort, heapsort, and binary search is provided. "
     "Complexity theory and asymptotic notation are formally introduced.",
     "sorting,searching,algorithms,complexity,binary search,mergesort",
     "Algorithms", 23000),

    ("The Fast Fourier Transform Algorithm",
     "Cooley, J., Tukey, J.",
     1965, "Mathematics of Computation",
     "We present the Cooley-Tukey fast Fourier transform algorithm. "
     "The algorithm computes the discrete Fourier transform in O(n log n) time. "
     "It revolutionised signal processing and has broad applications in computing.",
     "FFT,fast Fourier transform,algorithm,signal processing,complexity",
     "Algorithms", 18900),

    ("Dynamic Programming and Optimal Control",
     "Bellman, R.",
     1957, "Princeton University Press",
     "We introduce dynamic programming as a mathematical optimisation method. "
     "Complex problems are broken down into simpler overlapping subproblems. "
     "Applications include sequence alignment, shortest paths, and resource allocation.",
     "dynamic programming,optimisation,subproblems,Bellman,algorithm",
     "Algorithms", 16700),

    ("Greedy Algorithms and Matroids",
     "Korte, B., Vygen, J.",
     2000, "Combinatorial Optimization",
     "We analyse greedy algorithms in the context of matroid theory. "
     "Necessary and sufficient conditions for greedy optimality are characterised. "
     "Applications to spanning trees and scheduling problems are presented.",
     "greedy algorithm,matroid,combinatorial optimisation,spanning tree,complexity",
     "Algorithms", 3400),

    ("PageRank: The Anatomy of a Large-Scale Hypertextual Web Search Engine",
     "Brin, S., Page, L.",
     1998, "Computer Networks",
     "We describe PageRank, an algorithm for ranking web pages by importance. "
     "A page is important if other important pages link to it. "
     "PageRank forms the basis of the Google web search engine.",
     "PageRank,web search,link analysis,ranking algorithm,graph",
     "Algorithms", 29100),

    ("Bloom Filters: Space/Time Trade-offs in Hashing with Allowable Errors",
     "Bloom, B.",
     1970, "Communications of the ACM",
     "We present the Bloom filter, a space-efficient probabilistic data structure. "
     "It is used to test whether an element is a member of a set. "
     "False positives are possible but false negatives are not.",
     "Bloom filter,hashing,probabilistic,data structure,membership testing",
     "Algorithms", 7800),

    ("Quicksort: A Fast Sorting Scheme in Practice",
     "Hoare, C.",
     1962, "Communications of the ACM",
     "We present quicksort, a divide-and-conquer sorting algorithm. "
     "The algorithm partitions the array around a pivot element recursively. "
     "Quicksort has an average-case complexity of O(n log n).",
     "quicksort,sorting algorithm,divide and conquer,pivot,complexity",
     "Algorithms", 11300),
]


# ── Queries and relevance judgments ──────────────────────────────────────────
QUERIES = [
    "neural network",          # 1
    "database indexing",       # 2
    "image classification",    # 3
    "text summarization",      # 4
    "sorting algorithms",      # 5
]

# paper_id (1-based) sets that are relevant for each query
RELEVANT = {
    1: {1, 2, 3, 4, 5, 8, 9, 10, 11, 13, 16},   # neural network
    2: {21, 22, 26, 29, 23, 24, 25, 27, 28, 30}, # database indexing
    3: {32, 33, 34, 35, 37, 38, 40, 31, 36, 39}, # image classification
    4: {12, 15, 16, 17, 19, 20, 11, 14, 18},     # text summarization
    5: {41, 44, 47, 50, 43, 48, 49, 42, 45, 46}, # sorting algorithms
}


def insert_data(conn):
    cur = conn.cursor()

    # Insert papers
    cur.executemany(
        '''INSERT INTO papers (title, authors, year, journal, abstract,
                               keywords, category, citations)
           VALUES (?,?,?,?,?,?,?,?)''',
        PAPERS
    )
    print(f"Inserted {len(PAPERS)} papers.")

    # Insert queries
    for q in QUERIES:
        cur.execute('INSERT INTO queries (query_text) VALUES (?)', (q,))

    # Insert relevance judgments (all 50 papers judged per query)
    for qid in range(1, 6):
        relevant_ids = RELEVANT[qid]
        for pid in range(1, 51):
            rel = 1 if pid in relevant_ids else 0
            cur.execute(
                'INSERT INTO relevance_judgments (query_id, paper_id, relevant) VALUES (?,?,?)',
                (qid, pid, rel)
            )
    print("Inserted queries and relevance judgments.")
    conn.commit()


def main():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_connection()
    create_tables(conn)
    insert_data(conn)
    conn.close()
    print(f"\nDatabase ready at: {DB_PATH}")


if __name__ == '__main__':
    main()
