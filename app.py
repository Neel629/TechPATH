import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import re
from collections import Counter

# Set page configuration with a highly searchable SEO title
st.set_page_config(page_title="TechPath | AI Job Market Analyzer & Career Roadmap", page_icon="Logo Techpath.png", layout="wide", initial_sidebar_state="expanded")

# Inject SEO Meta Tags into the HTML
st.markdown("""
    <meta name="description" content="TechPath is a data-driven career analyzer that maps your IT skills to high-demand roles like Data Scientist and ML Engineer, providing step-by-step master guides and AI tool recommendations.">
    <meta name="keywords" content="IT jobs, AI career, Machine Learning roadmap, Data Science skills, tech career guide, Streamlit app">
    <meta name="author" content="Neel">
""", unsafe_allow_html=True)

# --- Custom CSS for Minimal White Theme ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

    /* Base Styling */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif !important;
        background-color: #FFFFFF !important;
        color: #111827 !important;
    }
    
    .stApp {
        background-color: #FFFFFF !important;
    }

    /* Hide standard header/footer */
    header {visibility: hidden;}
    footer {visibility: hidden;}

    /* Topography and Headers */
    h1, h2, h3, h4, h5, h6 {
        color: #111827 !important;
        font-weight: 600 !important;
    }
    
    h1 {
        font-size: 2.5rem !important;
        margin-bottom: 0.5rem !important;
        border-bottom: 2px solid #E5E7EB;
        padding-bottom: 10px;
    }
    
    h2 {
        font-size: 1.75rem !important;
        border-bottom: 1px solid #E5E7EB;
        padding-bottom: 8px;
        margin-top: 2rem !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #F9FAFB !important;
        border-right: 1px solid #E5E7EB;
    }

    /* Buttons */
    .stButton>button {
        background-color: #FFFFFF;
        color: #111827;
        border: 1px solid #D1D5DB;
        border-radius: 6px;
        padding: 8px 16px;
        font-weight: 500;
        transition: all 0.2s ease;
    }
    .stButton>button:hover {
        background-color: #F3F4F6;
        border-color: #9CA3AF;
        color: #111827;
    }

    /* Metrics */
    [data-testid="stMetricValue"] {
        color: #111827 !important;
        font-size: 2rem !important;
        font-weight: 600 !important;
    }
    [data-testid="stMetricLabel"] {
        color: #6B7280 !important;
        font-size: 1rem !important;
    }
    
    /* Highlight */
    .highlight {
        font-weight: 600;
        color: #2563EB;
    }

    /* Plotly graph background transparency fix */
    .js-plotly-plot .plotly .bg {
        fill: transparent !important;
    }
    .js-plotly-plot .plotly .paper-bg {
        fill: transparent !important;
    }

</style>
""", unsafe_allow_html=True)

# --- Tool Level Mapping & Role Data ---
TOOL_LEVEL_MAPPING = {
    # Data / Analysis
    "Excel": "Beginner", "SQL": "Beginner", "Google Analytics": "Beginner", "Metabase": "Beginner",
    "Python": "Beginner", "R": "Beginner", "Tableau": "Intermediate", "Power BI": "Intermediate", 
    "Pandas": "Intermediate", "NumPy": "Intermediate", "Scikit-learn": "Intermediate",
    "Apache Spark": "Advanced", "Hadoop": "Advanced", "Databricks": "Advanced",
    "Jupyter": "Beginner", "Statsmodels": "Intermediate", "SQL Server": "Beginner",
    
    # SWE / ML Eng
    "Git": "Beginner", "Jira": "Beginner", "Figma": "Beginner", "Notion": "Beginner", "Amplitude": "Intermediate", "Mixpanel": "Intermediate",
    "Docker": "Advanced", "FastAPI": "Intermediate", "Flask": "Intermediate", 
    "Kubernetes": "Master", "Terraform": "Master", "AWS": "Advanced", "GCP": "Advanced", "Azure": "Advanced",
    "C++": "Intermediate", "CUDA": "Master",
    
    # ML / NLP / CV
    "OpenCV": "Intermediate", "NLTK": "Intermediate", "Spacy": "Intermediate", "Regex": "Beginner",
    "TensorFlow": "Advanced", "PyTorch": "Advanced", "Keras": "Intermediate", "XGBoost": "Intermediate",
    "Elasticsearch": "Advanced", "Albumentations": "Intermediate", "SciPy": "Intermediate",
    "KDB+/q": "Master", "Zipline": "Advanced", "Hugging Face": "Advanced", "Pinecone": "Master"
}

ROLE_MASTERY_DATA = {
    "Data Analyst": {
        "Beginner": {
            "skills": ["Excel", "Data Cleaning", "Data Validation", "Basic Statistics", "Data Visualization Fundamentals", "SQL Basics", "Business Metrics", "Data Storytelling"],
            "traditional_tools": ["Microsoft Excel", "Google Sheets", "MySQL", "PostgreSQL", "Power BI"],
            "ai_tools": ["ChatGPT", "Claude", "NotebookLM", "Perplexity AI", "Rows AI"]
        },
        "Intermediate": {
            "skills": ["Advanced SQL", "Dashboard Building", "KPI Design", "Data Modeling", "Exploratory Data Analysis (EDA)", "Business Intelligence", "Data Warehousing Basics"],
            "traditional_tools": ["Power BI", "Tableau", "Python", "Jupyter Notebook", "SQL Server"],
            "ai_tools": ["Power BI Copilot", "Tableau Pulse", "Hex AI", "Polymer Search AI", "Akkio"]
        },
        "Advanced": {
            "skills": ["Statistical Analysis", "A/B Testing", "Forecasting", "Python Automation", "Data Pipelines", "Big Data Fundamentals", "Predictive Analytics"],
            "traditional_tools": ["Python", "Pandas", "NumPy", "Matplotlib", "Apache Spark", "Snowflake", "Databricks"],
            "ai_tools": ["Databricks AI Assistant", "ThoughtSpot AI", "Julius AI"]
        },
        "Master": {
            "skills": ["Data Strategy", "Analytics Leadership", "Experimentation Systems", "Revenue Analytics", "Product Analytics", "Data Governance", "Executive Reporting"],
            "traditional_tools": ["Snowflake", "Databricks", "Airflow", "dbt", "Looker"],
            "ai_tools": ["Tellius AI", "Dataiku AI Analytics", "ThoughtSpot Sage"]
        }
    },
    "Data Scientist": {
        "Beginner": {
            "skills": ["Python", "Statistics", "Probability", "Linear Algebra", "Data Wrangling", "EDA"],
            "traditional_tools": ["Python", "Jupyter", "Pandas", "NumPy", "Matplotlib"],
            "ai_tools": ["ChatGPT", "Claude", "NotebookLM", "Perplexity", "Julius AI"]
        },
        "Intermediate": {
            "skills": ["Machine Learning Fundamentals", "Feature Engineering", "Model Evaluation", "Regression", "Classification", "Clustering"],
            "traditional_tools": ["Scikit-learn", "XGBoost", "LightGBM", "MLflow", "Weights & Biases"],
            "ai_tools": ["Google Colab AI", "DataRobot AI Platform", "H2O AI Cloud"]
        },
        "Advanced": {
            "skills": ["Deep Learning", "Neural Networks", "Time Series Forecasting", "Recommendation Systems", "MLOps Basics"],
            "traditional_tools": ["TensorFlow", "PyTorch", "Keras", "Docker", "FastAPI"],
            "ai_tools": ["Vertex AI", "Azure AI Studio", "Amazon SageMaker"]
        },
        "Master": {
            "skills": ["Research-Level ML", "Reinforcement Learning", "Generative AI", "LLM Architecture", "Distributed Training", "AI Strategy"],
            "traditional_tools": ["Ray", "Kubeflow", "MLflow", "Kubernetes", "Apache Spark"],
            "ai_tools": ["Hugging Face Hub", "OpenAI Platform", "Anthropic API Platform"]
        }
    },
    "ML Engineer": {
        "Beginner": {
            "skills": ["Python", "OOP", "Git", "SQL", "Data Structures"],
            "traditional_tools": ["Python", "Git", "GitHub", "VS Code", "PostgreSQL"],
            "ai_tools": ["ChatGPT", "Claude", "Cursor", "GitHub Copilot", "Perplexity"]
        },
        "Intermediate": {
            "skills": ["ML Algorithms", "Feature Engineering", "APIs", "Model Deployment"],
            "traditional_tools": ["Scikit-learn", "FastAPI", "Docker", "MLflow", "Weights & Biases"],
            "ai_tools": ["GitHub Copilot", "Cursor", "Codeium", "Tabnine", "Continue.dev"]
        },
        "Advanced": {
            "skills": ["MLOps", "CI/CD", "Monitoring", "Distributed Systems"],
            "traditional_tools": ["Kubeflow", "Airflow", "Kubernetes", "Spark", "Terraform"],
            "ai_tools": ["Databricks Assistant", "Vertex AI", "SageMaker"]
        },
        "Master": {
            "skills": ["Production AI Systems", "LLMOps", "Infrastructure Design", "AI Architecture"],
            "traditional_tools": ["Ray", "Kubernetes", "Kafka", "LangGraph", "vLLM"],
            "ai_tools": ["OpenAI Platform", "Hugging Face", "Anthropic API"]
        }
    },
    "NLP Engineer": {
        "Beginner": {
            "skills": ["Text Processing", "Python", "Regex", "NLP Basics"],
            "traditional_tools": ["NLTK", "SpaCy", "Pandas", "Jupyter"],
            "ai_tools": ["ChatGPT", "Claude", "Perplexity"]
        },
        "Intermediate": {
            "skills": ["Sentiment Analysis", "Text Classification", "Embeddings", "Vector Databases"],
            "traditional_tools": ["Transformers", "FAISS", "ChromaDB", "Pinecone"],
            "ai_tools": ["OpenAI API", "Cohere", "Voyage AI"]
        },
        "Advanced": {
            "skills": ["RAG Systems", "Fine-Tuning", "LLM Evaluation", "Prompt Engineering"],
            "traditional_tools": ["LangChain", "LangGraph", "LlamaIndex", "Weaviate"],
            "ai_tools": ["Hugging Face", "OpenAI", "Anthropic"]
        },
        "Master": {
            "skills": ["Multi-Agent Systems", "Enterprise AI", "LLM Architecture"],
            "traditional_tools": ["vLLM", "Triton", "Ray Serve", "DSPy"],
            "ai_tools": ["Claude API", "OpenAI Platform", "Gemini API"]
        }
    },
    "Computer Vision Engineer": {
        "Beginner": {
            "skills": ["Image Processing", "OpenCV", "Python", "NumPy"],
            "traditional_tools": ["OpenCV", "Jupyter", "Python"],
            "ai_tools": ["ChatGPT", "Claude", "Roboflow"]
        },
        "Intermediate": {
            "skills": ["CNNs", "Object Detection", "Segmentation"],
            "traditional_tools": ["TensorFlow", "PyTorch", "YOLO"],
            "ai_tools": ["Roboflow", "Label Studio AI", "Ultralytics"]
        },
        "Advanced": {
            "skills": ["Vision Transformers", "Multimodal AI", "Video Analytics"],
            "traditional_tools": ["Detectron2", "MMDetection", "DeepStream"],
            "ai_tools": ["Hugging Face Vision Models", "Vertex AI Vision"]
        },
        "Master": {
            "skills": ["Autonomous Systems", "Edge AI", "Foundation Models"],
            "traditional_tools": ["NVIDIA CUDA", "TensorRT", "Triton Inference Server"],
            "ai_tools": ["NVIDIA AI Enterprise", "Gemini Vision"]
        }
    },
    "AI Product Manager": {
        "Beginner": {
            "skills": ["Product Thinking", "User Research", "Market Research", "Agile"],
            "traditional_tools": ["Notion", "Jira", "Trello"],
            "ai_tools": ["ChatGPT", "Claude", "Perplexity"]
        },
        "Intermediate": {
            "skills": ["Product Analytics", "Experimentation", "User Journey Mapping"],
            "traditional_tools": ["Mixpanel", "Amplitude", "Power BI"],
            "ai_tools": ["Gamma", "Tome", "Notion AI"]
        },
        "Advanced": {
            "skills": ["AI Product Design", "AI Governance", "AI Roadmaps"],
            "traditional_tools": ["Figma", "Miro", "Productboard"],
            "ai_tools": ["Claude", "OpenAI Platform", "NotebookLM"]
        },
        "Master": {
            "skills": ["AI Strategy", "AI Economics", "Enterprise AI Transformation"],
            "traditional_tools": ["Productboard", "Tableau", "Snowflake"],
            "ai_tools": ["OpenAI Enterprise", "Anthropic Enterprise"]
        }
    },
    "Quant Researcher": {
        "Beginner": {
            "skills": ["Probability", "Statistics", "Python", "Financial Markets"],
            "traditional_tools": ["Python", "Excel", "Pandas"],
            "ai_tools": ["ChatGPT", "Claude", "Perplexity"]
        },
        "Intermediate": {
            "skills": ["Time Series Analysis", "Portfolio Theory", "Factor Investing"],
            "traditional_tools": ["NumPy", "SciPy", "Statsmodels"],
            "ai_tools": ["Julius AI", "DataRobot"]
        },
        "Advanced": {
            "skills": ["Quantitative Modeling", "Algorithmic Trading", "Risk Analytics"],
            "traditional_tools": ["QuantConnect", "Backtrader", "PyPortfolioOpt"],
            "ai_tools": ["BloombergGPT-style Financial Models", "OpenAI API"]
        },
        "Master": {
            "skills": ["High-Frequency Trading", "Stochastic Calculus", "Market Microstructure", "Alpha Research"],
            "traditional_tools": ["KDB+", "Apache Kafka", "Spark"],
            "ai_tools": ["Custom LLMs", "Proprietary Quant AI Systems"]
        }
    }
}


# --- Data Loading and Preprocessing ---
@st.cache_data
def load_data():
    try:
        df = pd.read_csv("ai_job_market.csv")
        
        # Parse salary
        def parse_salary(sal_str):
            if pd.isna(sal_str):
                return 0, 0
            nums = re.findall(r'\d+', str(sal_str))
            if len(nums) == 2:
                return int(nums[0]), int(nums[1])
            elif len(nums) == 1:
                return int(nums[0]), int(nums[0])
            return 0, 0

        df['salary_min_usd'], df['salary_max_usd'] = zip(*df['salary_range_usd'].apply(parse_salary))
        df['salary_avg_usd'] = (df['salary_min_usd'] + df['salary_max_usd']) / 2
        
        # Convert to INR LPA (1 USD = 83 INR, 1 Lakh = 100,000)
        conversion_rate = 83
        df['salary_avg_lpa'] = (df['salary_avg_usd'] * conversion_rate) / 100000
        
        # Clean skills and tools (comma separated)
        df['skills_list'] = df['skills_required'].fillna("").apply(lambda x: [s.strip() for s in str(x).split(',') if s.strip()])
        df['tools_list'] = df['tools_preferred'].fillna("").apply(lambda x: [s.strip() for s in str(x).split(',') if s.strip()])
        
        return df
    except Exception as e:
        return pd.DataFrame()

df = load_data()

if df.empty:
    st.error("Could not load data from 'ai_job_market.csv'. Please make sure the file exists.")
    st.stop()

# Get all unique skills for multiselect
all_skills = []
for skills in df['skills_list']:
    all_skills.extend(skills)
unique_skills = sorted(list(set(all_skills)))

# --- Main Layout ---
st.image("Logo Techpath.png", width=80)
st.title("TechPath")
st.markdown("Navigate the IT & AI job market with clear, data-driven insights.")

with st.popover("⚙️ Your Skills"):
    st.markdown("**Define your profile to get personalized recommendations.**")
    selected_skills = st.multiselect(
        "Select your current skills:",
        options=unique_skills,
        default=["Python", "SQL"] if "Python" in unique_skills and "SQL" in unique_skills else []
    )

if not selected_skills:
    st.warning("Please select at least one skill from the Settings button above to see personalized recommendations.")
else:
    # --- Recommendation Engine Logic ---
    df['match_score'] = df['skills_list'].apply(lambda x: len(set(x).intersection(set(selected_skills))))
    matched_df = df[df['match_score'] > 0]
    
    if matched_df.empty:
        st.info("No direct matches found for these skills in the dataset. Try adding more general skills.")
    else:
        top_roles = matched_df.groupby('job_title')['match_score'].mean().sort_values(ascending=False).head(3)
        best_role = top_roles.index[0]
        
        missing_skills = []
        tools_to_learn = []
        
        for idx, row in matched_df.iterrows():
            if row['job_title'] in top_roles.index:
                missing_skills.extend([s for s in row['skills_list'] if s not in selected_skills])
                tools_to_learn.extend(row['tools_list'])
                
        top_missing_skills = [s for s, count in Counter(missing_skills).most_common(5)]
        top_tools = [t for t, count in Counter(tools_to_learn).most_common(5)]
        
        st.markdown("## Your Recommendations")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Top Role Match", best_role)
        with col2:
            st.markdown("#### Skills to Learn")
            for s in top_missing_skills:
                st.markdown(f"- <span class='highlight'>{s}</span>", unsafe_allow_html=True)
        with col3:
            st.markdown("#### Preferred Tools")
            for t in top_tools:
                st.markdown(f"- <span class='highlight'>{t}</span>", unsafe_allow_html=True)

        # --- Role Mastery Guide ---
        st.markdown("## Role Mastery Guide")
        role_select = st.selectbox("Select a role to view mastery steps and tools:", list(ROLE_MASTERY_DATA.keys()), index=list(ROLE_MASTERY_DATA.keys()).index(best_role) if best_role in ROLE_MASTERY_DATA else 0)
        
        level_select = st.select_slider(
            "Select Your Current Level:",
            options=["Beginner", "Intermediate", "Advanced", "Master"],
            value="Beginner"
        )
        
        st.markdown(f"#### {level_select} Core Skills for {role_select}")
        skills_html = "".join([f"<span class='highlight' style='margin-right: 10px; padding: 4px 8px; border: 1px solid #E5E7EB; border-radius: 4px; display: inline-block; margin-bottom: 5px;'>{s}</span>" for s in ROLE_MASTERY_DATA[role_select][level_select]["skills"]])
        st.markdown(f"<div style='margin-bottom: 20px;'>{skills_html}</div>", unsafe_allow_html=True)
        
        t_col1, t_col2, t_col3 = st.columns(3)
        with t_col1:
            st.markdown(f"#### Recommended Tools")
            for tool in ROLE_MASTERY_DATA[role_select][level_select]["traditional_tools"]:
                st.markdown(f"- [{tool}](https://www.google.com/search?q={tool.replace(' ', '+')}+tool)")
        with t_col2:
            st.markdown(f"#### AI Tools")
            for tool in ROLE_MASTERY_DATA[role_select][level_select]["ai_tools"]:
                st.markdown(f"- [{tool}](https://www.google.com/search?q={tool.replace(' ', '+')}+AI+tool)")
        with t_col3:
            st.markdown(f"#### Data-Based Tools")
            role_df = df[df['job_title'] == role_select]
            if not role_df.empty:
                role_tools = []
                for t_list in role_df['tools_list']:
                    role_tools.extend(t_list)
                    
                filtered_tools = []
                for tool in role_tools:
                    mapped_level = TOOL_LEVEL_MAPPING.get(tool, "Intermediate")
                    if mapped_level == level_select:
                        filtered_tools.append(tool)
                        
                top_role_tools = [t[0] for t in Counter(filtered_tools).most_common(6)]
                
                if not top_role_tools:
                    st.markdown("*No specific tools mapped to this level in the dataset. Showing general top tools instead.*")
                    top_role_tools = [t[0] for t in Counter(role_tools).most_common(6)]
            else:
                top_role_tools = ["No data available"]
                
            for tool in top_role_tools:
                st.markdown(f"- [{tool}](https://www.google.com/search?q={tool.replace(' ', '+')}+tool)")

# --- Deep Analysis ---
st.markdown("## Deep Market Analysis")

d_col1, d_col2 = st.columns(2)

with d_col1:
    st.markdown("#### Salary by Location (LPA)")
    
    loc_salary = df.groupby('location')['salary_avg_lpa'].mean().sort_values(ascending=False).head(10).reset_index()
    
    fig1 = px.bar(
        loc_salary, x='salary_avg_lpa', y='location', orientation='h',
        color='location', color_discrete_sequence=px.colors.qualitative.Vivid,
        labels={'salary_avg_lpa': 'Average Salary (Lakhs INR)', 'location': 'Location'},
        text_auto='.1f'
    )
    fig1.update_traces(textposition='outside')
    fig1.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#111827'),
        xaxis=dict(showgrid=True, gridcolor='#E5E7EB'),
        yaxis=dict(showgrid=False),
        margin=dict(l=0, r=0, t=0, b=0),
        showlegend=False
    )
    fig1.update_yaxes(autorange="reversed")
    st.plotly_chart(fig1, use_container_width=True)

with d_col2:
    st.markdown("#### Demand Frequency by Role")
    
    job_counts = df['job_title'].value_counts().reset_index().head(10)
    job_counts.columns = ['job_title', 'count']
    
    fig2 = px.pie(
        job_counts, values='count', names='job_title', hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Pastel,
        labels={'count': 'Number of Postings', 'job_title': 'Job Title'}
    )
    fig2.update_traces(textposition='inside', textinfo='percent+label')
    fig2.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#111827'),
        margin=dict(l=0, r=0, t=0, b=0),
        showlegend=False
    )
    st.plotly_chart(fig2, use_container_width=True)

# Industry Insights
st.markdown("#### Top Hiring Industries")
industry_counts = df['industry'].value_counts().reset_index().head(5)
industry_counts.columns = ['industry', 'count']

fig3 = px.bar(
    industry_counts, x='industry', y='count',
    color='industry', color_discrete_sequence=px.colors.qualitative.Set2,
    labels={'count': 'Number of Postings', 'industry': 'Industry'},
    text_auto=True
)
fig3.update_traces(textposition='outside')
fig3.update_layout(
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)',
    font=dict(color='#111827'),
    xaxis=dict(showgrid=False),
    yaxis=dict(showgrid=True, gridcolor='#E5E7EB'),
    margin=dict(l=0, r=0, t=0, b=0),
    showlegend=False
)
st.plotly_chart(fig3, use_container_width=True)

st.markdown("---")
st.markdown("<div style='text-align: center; color: #6B7280; font-size: 0.875rem;'>Built for IT Students</div>", unsafe_allow_html=True)
