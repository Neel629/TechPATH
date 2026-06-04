import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import re
from collections import Counter

# Set page configuration
st.set_page_config(page_title="TechPath", layout="wide", initial_sidebar_state="expanded")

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

# --- Role Data (Normal Tools vs AI Tools & steps) ---
ROLE_MASTERY_DATA = {
    "Data Analyst": {
        "steps": [
            "1. Master SQL for data extraction and manipulation.",
            "2. Learn Python/R for data cleaning and exploratory data analysis (EDA).",
            "3. Understand visualization tools like Power BI or Tableau.",
            "4. Learn basic statistics and A/B testing methodologies.",
            "5. Build projects focusing on actionable business insights."
        ],
        "normal_tools": ["[Tableau](https://www.tableau.com/)", "[Power BI](https://powerbi.microsoft.com/)", "[Excel](https://www.microsoft.com/en-us/microsoft-365/excel)", "[SQL Server](https://www.microsoft.com/en-us/sql-server)", "[Google Analytics](https://analytics.google.com/)", "[Metabase](https://www.metabase.com/)"],
        "ai_tools": ["[ChatGPT (Data Analysis)](https://chat.openai.com/)", "[GitHub Copilot](https://github.com/features/copilot)", "[Julius AI](https://julius.ai/)", "[Claude 3](https://claude.ai/)", "[Akkio](https://www.akkio.com/)"]
    },
    "Data Scientist": {
        "steps": [
            "1. Deepen knowledge in probability, statistics, and linear algebra.",
            "2. Master machine learning algorithms (regression, classification, clustering).",
            "3. Learn model evaluation and hyperparameter tuning.",
            "4. Understand big data technologies (Spark, Hadoop) if dealing with scale.",
            "5. Deploy basic models using Flask, FastAPI, or Streamlit."
        ],
        "normal_tools": ["[Pandas](https://pandas.pydata.org/)", "[Scikit-learn](https://scikit-learn.org/)", "[Apache Spark](https://spark.apache.org/)", "[Databricks](https://www.databricks.com/)", "[Jupyter](https://jupyter.org/)", "[FastAPI](https://fastapi.tiangolo.com/)"],
        "ai_tools": ["[TensorFlow](https://www.tensorflow.org/)", "[PyTorch](https://pytorch.org/)", "[XGBoost](https://xgboost.readthedocs.io/)", "[MLflow](https://mlflow.org/)", "[H2O.ai](https://h2o.ai/)", "[DataRobot](https://www.datarobot.com/)"]
    },
    "ML Engineer": {
        "steps": [
            "1. Solidify software engineering principles (OOP, Git, CI/CD).",
            "2. Master deep learning frameworks like PyTorch or TensorFlow.",
            "3. Learn MLOps (model deployment, monitoring, model registries).",
            "4. Get comfortable with cloud platforms (AWS/GCP/Azure) and Docker/Kubernetes.",
            "5. Optimize models for production (ONNX, TensorRT)."
        ],
        "normal_tools": ["[Docker](https://www.docker.com/)", "[Kubernetes](https://kubernetes.io/)", "[AWS/GCP](https://aws.amazon.com/)", "[Git](https://git-scm.com/)", "[FastAPI](https://fastapi.tiangolo.com/)", "[Terraform](https://www.terraform.io/)"],
        "ai_tools": ["[PyTorch](https://pytorch.org/)", "[TensorFlow](https://www.tensorflow.org/)", "[AWS SageMaker](https://aws.amazon.com/sagemaker/)", "[KubeFlow](https://www.kubeflow.org/)", "[MLflow](https://mlflow.org/)", "[Weights & Biases](https://wandb.ai/)"]
    },
    "NLP Engineer": {
        "steps": [
            "1. Learn text processing fundamentals (tokenization, stemming, TF-IDF).",
            "2. Understand word embeddings (Word2Vec, GloVe).",
            "3. Master Transformers and attention mechanisms.",
            "4. Get hands-on with Hugging Face ecosystem and LLM fine-tuning.",
            "5. Learn prompt engineering and RAG architectures."
        ],
        "normal_tools": ["[Python](https://www.python.org/)", "[NLTK](https://www.nltk.org/)", "[Spacy](https://spacy.io/)", "[Elasticsearch](https://www.elastic.co/)"],
        "ai_tools": ["[Hugging Face Transformers](https://huggingface.co/docs/transformers/)", "[LangChain](https://www.langchain.com/)", "[LlamaIndex](https://www.llamaindex.ai/)", "[OpenAI API](https://platform.openai.com/)", "[Pinecone](https://www.pinecone.io/)"]
    },
    "Computer Vision Engineer": {
        "steps": [
            "1. Learn image processing basics with OpenCV.",
            "2. Understand CNN architectures (ResNet, YOLO, EfficientNet).",
            "3. Practice object detection, segmentation, and image generation.",
            "4. Learn to handle and augment large image datasets.",
            "5. Optimize inference for edge devices (CUDA, TensorRT)."
        ],
        "normal_tools": ["[OpenCV](https://opencv.org/)", "[Python](https://www.python.org/)", "[C++](https://isocpp.org/)", "[CUDA](https://developer.nvidia.com/cuda-toolkit)", "[Albumentations](https://albumentations.ai/)"],
        "ai_tools": ["[PyTorch Vision](https://pytorch.org/vision/stable/index.html)", "[TensorFlow Object Detection](https://github.com/tensorflow/models/tree/master/research/object_detection)", "[YOLO](https://pjreddie.com/darknet/yolo/)", "[Roboflow](https://roboflow.com/)", "[Midjourney API](https://www.midjourney.com/)"]
    },
    "AI Product Manager": {
        "steps": [
            "1. Understand the AI/ML lifecycle from data to deployment.",
            "2. Learn to define AI metrics vs Business metrics.",
            "3. Master stakeholder communication and requirement gathering.",
            "4. Understand data privacy, ethics, and bias in AI.",
            "5. Stay updated with generative AI capabilities to identify product opportunities."
        ],
        "normal_tools": ["[Jira](https://www.atlassian.com/software/jira)", "[Mixpanel](https://mixpanel.com/)", "[Figma](https://www.figma.com/)", "[Notion](https://www.notion.so/)", "[Amplitude](https://amplitude.com/)"],
        "ai_tools": ["[ChatGPT/Claude (Brainstorming)](https://chat.openai.com/)", "[Perplexity](https://www.perplexity.ai/)", "[Midjourney (Mockups)](https://www.midjourney.com/)", "[GitHub Copilot](https://github.com/features/copilot)"]
    },
    "Quant Researcher": {
        "steps": [
            "1. Master advanced calculus, probability, and stochastic calculus.",
            "2. Learn time series analysis and econometrics.",
            "3. Implement quantitative models in Python or C++.",
            "4. Backtest trading strategies ensuring no data leakage.",
            "5. Understand market microstructure and algorithmic trading."
        ],
        "normal_tools": ["[KDB+/q](https://kx.com/)", "[Pandas](https://pandas.pydata.org/)", "[NumPy](https://numpy.org/)", "[C++](https://isocpp.org/)", "[SciPy](https://scipy.org/)", "[Zipline](https://zipline.ml/)"],
        "ai_tools": ["[TensorFlow (Deep Quant)](https://www.tensorflow.org/)", "[PyTorch](https://pytorch.org/)", "[Ray RLlib](https://docs.ray.io/en/latest/rllib/index.html)", "[Keras](https://keras.io/)"]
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

# --- Sidebar ---
st.sidebar.title("Settings")
st.sidebar.markdown("Define your profile to get personalized recommendations.")

selected_skills = st.sidebar.multiselect(
    "Select your current skills:",
    options=unique_skills,
    default=["Python", "SQL"] if "Python" in unique_skills and "SQL" in unique_skills else []
)

# --- Main Layout ---
st.title("TechPath")
st.markdown("Navigate the IT & AI job market with clear, data-driven insights.")

if not selected_skills:
    st.warning("Please select at least one skill from the sidebar to see personalized recommendations.")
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
        
        st.markdown(f"#### Steps to Master {role_select}")
        for step in ROLE_MASTERY_DATA[role_select]["steps"]:
            st.markdown(f"- {step}")
        
        t_col1, t_col2 = st.columns(2)
        with t_col1:
            st.markdown("#### Normal Tools (From Data)")
            role_df = df[df['job_title'] == role_select]
            if not role_df.empty:
                role_tools = []
                for t_list in role_df['tools_list']:
                    role_tools.extend(t_list)
                # Ensure we have data
                top_role_tools = [t[0] for t in Counter(role_tools).most_common(6)]
            else:
                top_role_tools = ["No data available"]
                
            for tool in top_role_tools:
                st.markdown(f"- [{tool}](https://www.google.com/search?q={tool.replace(' ', '+')}+tool)")
        with t_col2:
            st.markdown("#### AI Tools")
            for tool in ROLE_MASTERY_DATA[role_select]["ai_tools"]:
                st.markdown(f"- <span class='highlight'>{tool}</span>", unsafe_allow_html=True)

# --- Deep Analysis ---
st.markdown("## Deep Market Analysis")

d_col1, d_col2 = st.columns(2)

with d_col1:
    st.markdown("#### Salary by Location (LPA)")
    
    loc_salary = df.groupby('location')['salary_avg_lpa'].mean().sort_values(ascending=False).head(10).reset_index()
    
    fig1 = px.bar(
        loc_salary, x='salary_avg_lpa', y='location', orientation='h',
        color='location', color_discrete_sequence=px.colors.qualitative.Vivid,
        labels={'salary_avg_lpa': 'Average Salary (Lakhs INR)', 'location': 'Location'}
    )
    fig1.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#111827'),
        xaxis=dict(showgrid=True, gridcolor='#E5E7EB'),
        yaxis=dict(showgrid=False),
        margin=dict(l=0, r=0, t=0, b=0)
    )
    fig1.update_yaxes(autorange="reversed")
    st.plotly_chart(fig1, use_container_width=True)

with d_col2:
    st.markdown("#### Demand Frequency by Role")
    
    job_counts = df['job_title'].value_counts().reset_index().head(10)
    job_counts.columns = ['job_title', 'count']
    
    fig2 = px.pie(
        job_counts, values='count', names='job_title', hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    fig2.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#111827'),
        margin=dict(l=0, r=0, t=0, b=0),
        legend=dict(orientation="h", yanchor="bottom", y=-0.5, xanchor="center", x=0.5)
    )
    st.plotly_chart(fig2, use_container_width=True)

# Industry Insights
st.markdown("#### Top Hiring Industries")
industry_counts = df['industry'].value_counts().reset_index().head(5)
industry_counts.columns = ['industry', 'count']

fig3 = px.bar(
    industry_counts, x='industry', y='count',
    color='industry', color_discrete_sequence=px.colors.qualitative.Set2,
    labels={'count': 'Number of Postings', 'industry': 'Industry'}
)
fig3.update_layout(
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)',
    font=dict(color='#111827'),
    xaxis=dict(showgrid=False),
    yaxis=dict(showgrid=True, gridcolor='#E5E7EB'),
    margin=dict(l=0, r=0, t=0, b=0)
)
st.plotly_chart(fig3, use_container_width=True)

st.markdown("---")
st.markdown("<div style='text-align: center; color: #6B7280; font-size: 0.875rem;'>Built for IT Students</div>", unsafe_allow_html=True)
