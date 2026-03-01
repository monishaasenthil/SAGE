from langchain_community.chat_models import ChatOllama
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from backend.rag.retriever import get_retriever, initialize_rag

def generate_study_plan(subtopic):
    """
    Generate personalized study plan using local RAG
    Uses Ollama for LLM, ChromaDB for vector store, sentence-transformers for embeddings
    """
    try:
        # Initialize RAG system if needed
        retriever = get_retriever()
        
        # Initialize local LLM via Ollama
        llm = ChatOllama(
            model="mistral",
            temperature=0.4,
            # Add these parameters for better performance
            top_k=10,
            top_p=0.9,
            repeat_penalty=1.1
        )
        
        # Create custom prompt template
        template = """
        You are an expert GATE exam tutor specializing in Computer Science.
        Based on the provided context, create a comprehensive study plan for the student.
        
        Context: {context}
        
        Student's Weak Area: {subtopic}
        
        Provide a detailed study plan including:
        1. Concept Explanation (simple, clear language)
        2. Why This Topic is Important in GATE (exam relevance)
        3. Step-by-Step Improvement Strategy
        4. Practice Resources and Methods
        5. Time Management Tips
        6. Common Mistakes to Avoid
        
        Format your response in clear sections with bullet points.
        Be encouraging and practical.
        
        Study Plan:
        """
        
        prompt = PromptTemplate(
            template=template,
            input_variables=["context", "subtopic"]
        )
        
        # Create RAG chain
        qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            retriever=retriever,
            chain_type="stuff",
            chain_type_kwargs={"prompt": prompt},
            return_source_documents=True
        )
        
        # Generate study plan
        query = f"Create a comprehensive study plan for improving understanding of {subtopic}"
        
        result = qa_chain({"query": query, "subtopic": subtopic})
        
        return {
            "success": True,
            "study_plan": result["result"],
            "source_documents": [
                {
                    "content": doc.page_content[:200] + "...",
                    "metadata": doc.metadata
                }
                for doc in result["source_documents"]
            ],
            "subtopic": subtopic
        }
        
    except Exception as e:
        # Fallback if Ollama is not available
        return get_fallback_study_plan(subtopic, str(e))

def get_fallback_study_plan(subtopic, error=None):
    """
    Fallback study plan when Ollama is not available
    """
    fallback_plans = {
        "Propositional Logic": """
        📚 Study Plan: Propositional Logic
        
        🎯 Concept Explanation:
        Propositional Logic deals with statements that are either true or false. It uses logical operators like AND, OR, NOT, and IMPLIES to combine these statements.
        
        🏆 Why Important in GATE:
        - Foundation for digital logic design
        - Essential for algorithm analysis
        - Frequently appears in reasoning questions (2-3 marks)
        
        📈 Improvement Strategy:
        1. **Week 1**: Master truth tables
           • Practice all 16 possible truth tables
           • Focus on implication and biconditional
        2. **Week 2**: Learn logical equivalences
           • Memorize De Morgan's laws
           • Practice distributive properties
        3. **Week 3**: Solve problems
           • Previous GATE questions
           • Practice simplification techniques
        
        💡 Practice Resources:
        - Previous 10 year GATE papers
        - "Discrete Mathematics" by Tremblay and Manohar
        - Online truth table generators
        
        ⏰ Time Management:
        - 30 minutes daily practice
        - Focus on one operator per day
        - Weekly mock tests
        
        ⚠️ Common Mistakes:
        - Confusing implication with converse
        - Forgetting operator precedence
        - Not practicing enough truth tables
        """,
        
        "First Order Logic": """
        📚 Study Plan: First Order Logic
        
        🎯 Concept Explanation:
        First Order Logic extends propositional logic with quantifiers (∀, ∃) and predicates, allowing reasoning about objects and their properties.
        
        🏆 Why Important in GATE:
        - Critical for database query languages
        - Used in program verification
        - Appears in theoretical CS questions
        
        📈 Improvement Strategy:
        1. **Week 1**: Understand predicates and quantifiers
        2. **Week 2**: Practice English to FOL translation
        3. **Week 3**: Learn validity and satisfiability
        
        💡 Practice Resources:
        - Database theory textbooks
        - Logic programming exercises
        - GATE previous papers
        
        ⏰ Time Management:
        - 45 minutes daily
        - Focus on translation exercises
        
        ⚠️ Common Mistakes:
        - Wrong quantifier scope
        - Incorrect predicate definitions
        """,
        
        "Binary Search Trees": """
        📚 Study Plan: Binary Search Trees
        
        🎯 Concept Explanation:
        BST is a tree data structure where left child < parent < right child, enabling efficient search, insertion, and deletion operations.
        
        🏆 Why Important in GATE:
        - Frequently tested data structure
        - Basis for balanced trees
        - Essential for algorithm design
        
        📈 Improvement Strategy:
        1. **Week 1**: Master basic operations
        2. **Week 2**: Practice all traversals
        3. **Week 3**: Study deletion cases
        
        💡 Practice Resources:
        - Implement BST from scratch
        - LeetCode BST problems
        - GATE previous papers
        
        ⏰ Time Management:
        - 1 hour coding practice daily
        - Visualize tree operations
        
        ⚠️ Common Mistakes:
        - Wrong deletion implementation
        - Confusing traversal orders
        """
    }
    
    # Return fallback plan or generic plan
    plan = fallback_plans.get(subtopic, f"""
    📚 Study Plan: {subtopic}
    
    🎯 Concept Explanation:
    This is an important topic in GATE Computer Science. Focus on understanding the fundamental concepts and practicing problems.
    
    🏆 Why Important in GATE:
    This topic frequently appears in GATE exams and carries significant marks.
    
    📈 Improvement Strategy:
    1. Study basic concepts thoroughly
    2. Practice previous GATE questions
    3. Solve numerical problems
    4. Review and revise regularly
    
    💡 Practice Resources:
    - Standard textbooks
    - Previous GATE papers
    - Online video lectures
    
    ⏰ Time Management:
    - 1 hour daily study
    - Weekly practice tests
    
    ⚠️ Common Mistakes:
    - Not enough practice
    - Ignoring basic concepts
    """)
    
    return {
        "success": False,
        "study_plan": plan,
        "fallback_reason": f"Ollama not available: {error}" if error else "Using fallback content",
        "subtopic": subtopic
    }

def initialize_rag_system():
    """
    Initialize the RAG system (call this once at startup)
    """
    try:
        initialize_rag()
        return True
    except Exception as e:
        print(f"⚠️ RAG initialization failed: {e}")
        return False
