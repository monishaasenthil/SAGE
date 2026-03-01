import os
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document
import json

# Initialize local sentence transformer model
def get_embedding_model():
    """Load and return sentence transformer model"""
    model = SentenceTransformer('all-MiniLM-L6-v2')  # Free, lightweight model
    return model

# Initialize local ChromaDB
def get_chroma_client():
    """Initialize local ChromaDB client"""
    client = chromadb.PersistentClient(path="./chroma_db")
    return client

# Create or get collection
def get_collection():
    """Get or create RAG collection"""
    client = get_chroma_client()
    
    try:
        collection = client.get_collection("sage_rag")
    except:
        collection = client.create_collection(
            name="sage_rag",
            metadata={"hnsw:space": "cosine"}
        )
    
    return collection

# Load study materials (you can expand this)
def load_study_materials():
    """Load study materials for RAG"""
    materials = [
        {
            "subtopic": "Propositional Logic",
            "content": """
            Propositional Logic is the foundation of discrete mathematics and computer science.
            
            Key Concepts:
            - Propositions: Statements that are either true or false
            - Logical operators: AND (∧), OR (∨), NOT (¬), IMPLIES (→)
            - Truth tables: Method to determine truth values
            - Logical equivalences: Rules to simplify expressions
            
            Importance in GATE:
            - Forms basis for digital logic design
            - Essential for algorithm analysis
            - Frequently appears in reasoning questions
            
            How to Improve:
            1. Practice truth table construction
            2. Memorize important logical equivalences
            3. Solve plenty of practice problems
            4. Focus on implication and biconditional operations
            
            Practice Strategy:
            - Start with basic propositions
            - Move to compound propositions
            - Practice simplification techniques
            - Solve previous GATE questions
            """,
            "topic": "Discrete Mathematics"
        },
        {
            "subtopic": "First Order Logic",
            "content": """
            First Order Logic (FOL) extends propositional logic with quantifiers and predicates.
            
            Key Concepts:
            - Predicates: Functions that return true/false
            - Quantifiers: Universal (∀) and Existential (∃)
            - Variables: Represent objects in domain
            - Formulas: Well-formed logical expressions
            
            Importance in GATE:
            - Critical for understanding database queries
            - Used in program verification
            - Appears in theoretical computer science questions
            
            How to Improve:
            1. Understand predicate symbols and interpretations
            2. Practice translating English to FOL
            3. Learn quantifier negation rules
            4. Study validity and satisfiability concepts
            
            Practice Strategy:
            - Practice translation exercises
            - Learn common FOL equivalences
            - Solve validity proof problems
            - Study database query examples
            """,
            "topic": "Discrete Mathematics"
        },
        {
            "subtopic": "Sets Relations Functions",
            "content": """
            Sets, Relations, and Functions are fundamental mathematical structures in computer science.
            
            Key Concepts:
            - Sets: Collections of distinct elements
            - Relations: Subsets of Cartesian products
            - Functions: Special relations with unique outputs
            - Properties: Reflexive, symmetric, transitive
            
            Importance in GATE:
            - Foundation for database theory
            - Essential for algorithm analysis
            - Used in graph theory and networks
            
            How to Improve:
            1. Master set operations (union, intersection, difference)
            2. Understand relation properties
            3. Practice function composition
            4. Study equivalence relations
            
            Practice Strategy:
            - Solve set theory problems
            - Practice relation property proofs
            - Study function types (one-to-one, onto)
            - Work on counting problems
            """,
            "topic": "Discrete Mathematics"
        },
        {
            "subtopic": "Time Complexity Analysis",
            "content": """
            Time Complexity Analysis measures algorithm efficiency as input size grows.
            
            Key Concepts:
            - Big O notation: Upper bound of growth rate
            - Big Omega: Lower bound of growth rate
            - Big Theta: Tight bound
            - Common complexities: O(1), O(log n), O(n), O(n log n), O(n²)
            
            Importance in GATE:
            - Core concept in algorithm design
            - Essential for performance optimization
            - Frequently tested in algorithm questions
            
            How to Improve:
            1. Master basic complexity analysis
            2. Practice analyzing loops and recursion
            3. Learn amortized analysis
            4. Study space-time tradeoffs
            
            Practice Strategy:
            - Analyze simple algorithms first
            - Practice recursive algorithm analysis
            - Study sorting algorithm complexities
            - Solve GATE previous questions
            """,
            "topic": "Algorithms"
        },
        {
            "subtopic": "Binary Search Trees",
            "content": """
            Binary Search Trees (BST) are fundamental data structures for efficient searching.
            
            Key Concepts:
            - BST property: Left < root < Right
            - Search operations: O(log n) average case
            - Insertion and deletion algorithms
            - Traversal methods: Inorder, preorder, postorder
            
            Importance in GATE:
            - Frequently tested data structure
            - Basis for balanced trees
            - Used in many algorithm problems
            
            How to Improve:
            1. Master BST operations
            2. Practice traversal implementations
            3. Understand height balancing
            4. Study deletion cases
            
            Practice Strategy:
            - Implement BST from scratch
            - Practice all three traversals
            - Solve BST-based problems
            - Study AVL and Red-Black trees
            """,
            "topic": "Programming & Data Structures"
        }
    ]
    
    return materials

# Initialize RAG system
def initialize_rag():
    """Initialize the RAG system with study materials"""
    print("🔧 Initializing local RAG system...")
    
    # Load materials
    materials = load_study_materials()
    print(f"📚 Loaded {len(materials)} study materials")
    
    # Get embedding model
    model = get_embedding_model()
    print("🤖 Loaded sentence transformer model")
    
    # Get collection
    collection = get_collection()
    
    # Check if already populated
    try:
        count = collection.count()
        if count > 0:
            print(f"✅ RAG system already initialized with {count} documents")
            return collection
    except:
        pass
    
    # Process and add documents
    documents = []
    metadatas = []
    ids = []
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    
    for i, material in enumerate(materials):
        # Split content into chunks
        chunks = text_splitter.split_text(material["content"])
        
        for j, chunk in enumerate(chunks):
            documents.append(chunk)
            metadatas.append({
                "subtopic": material["subtopic"],
                "topic": material["topic"],
                "chunk_id": f"{i}_{j}"
            })
            ids.append(f"doc_{i}_{j}")
    
    # Generate embeddings
    print("🔄 Generating embeddings...")
    embeddings = model.encode(documents)
    
    # Add to collection
    collection.add(
        documents=documents,
        metadatas=metadatas,
        ids=ids,
        embeddings=embeddings.tolist()
    )
    
    print(f"✅ RAG system initialized with {len(documents)} chunks")
    return collection

# Get retriever for RAG
def get_retriever():
    """Get retriever for RAG queries"""
    collection = get_collection()
    model = get_embedding_model()
    
    class LocalRetriever:
        def __init__(self, collection, model):
            self.collection = collection
            self.model = model
        
        def get_relevant_documents(self, query, k=3):
            """Retrieve relevant documents for query"""
            # Generate query embedding
            query_embedding = self.model.encode([query])
            
            # Search collection
            results = self.collection.query(
                query_embeddings=query_embedding.tolist(),
                n_results=k
            )
            
            # Convert to Document objects
            documents = []
            for i, (doc, metadata) in enumerate(zip(results["documents"][0], results["metadatas"][0])):
                documents.append(Document(
                    page_content=doc,
                    metadata=metadata
                ))
            
            return documents
    
    return LocalRetriever(collection, model)
