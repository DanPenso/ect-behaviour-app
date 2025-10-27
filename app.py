import streamlit as st
import pandas as pd
import re
import nltk # Need this if you use it in the matching function

# --- Configuration ---
st.set_page_config(layout="wide", page_title="ECT Behavior Strategy Generator")

# 1. Load Data with Caching
@st.cache_data
def load_data():
    # Use the relative path, assuming strategies_data.csv is in the same folder
    data = pd.read_csv('strategies_data.csv')
    return data

strategies_df = load_data()

# 2. Define the Core Matching Function (Copied from Jupyter)
def calculate_match_score(scenario_text, strategy_keywords):
    # This is your NLP logic
    scenario_tokens = set(re.findall(r'\b\w+\b', scenario_text.lower()))
    strategy_tokens = set(re.findall(r'\b\w+\b', strategy_keywords.lower()))
    return len(scenario_tokens.intersection(strategy_tokens))

st.title("Behavior Strategy Generator (Rosenshine Aligned)")
st.markdown("Enter a scenario to get data-backed, high-leverage behavior strategies.")

# Use st.form to batch inputs and only run logic when the button is clicked
with st.form("strategy_form"):
    # Input 1: Scenario Description
    input_scenario = st.text_area(
        "Describe the behavior issue in detail:",
        placeholder="e.g., 'The student is constantly shouting out and interrupting, seeking attention.'"
    )

    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Input 2: Age Group Filter
        input_age_group = st.selectbox(
            "Target Pupil Age Group:",
            options=strategies_df['Pupil_Age_Group'].unique() # Dynamically gets unique options
        )
    
    with col2:
        # Input 3: Intensity/Weighting Factor
        input_intensity = st.slider(
            "Behavior Frequency/Intensity (Weights Research Score):",
            min_value=1, max_value=5, value=3
        )

    # 4. Submission Button (MUST be inside the st.form block)
    submitted = st.form_submit_button("Generate Strategies")

    # --- EXECUTION BLOCK ---
if submitted:
    if not input_scenario:
        st.error("Please describe a scenario to get recommendations.")
    else:
        st.header("🎯 Top 3 Recommended Strategies")
        
        # 1. Initial Filter (Pupil Age Group) - Copied from Jupyter
        filtered_df = strategies_df[
            (strategies_df['Pupil_Age_Group'] == input_age_group) | 
            (strategies_df['Pupil_Age_Group'] == 'All')
        ].copy() # .copy() prevents Pandas setting warning
        
        # 2. Calculate NLP Match Score
        filtered_df['Match_Score'] = filtered_df['Keywords'].apply(
            lambda x: calculate_match_score(input_scenario, x)
        )

        # 3. Final Weighted Scoring (Weights from Jupyter)
        WEIGHT_NLP = 0.5   
        WEIGHT_RESEARCH = 0.5 + (input_intensity * 0.1) # Weight increases with intensity

        filtered_df['Final_Score'] = (filtered_df['Match_Score'] * WEIGHT_NLP) + \
                                     (filtered_df['Research_Rating'] * WEIGHT_RESEARCH)

        # 4. Sort and Select Top 3
        top_strategies = filtered_df.sort_values(by='Final_Score', ascending=False).head(3)

        # 5. Display Results (Using the corrected column name 'Rosenshine Principle')
        if top_strategies.empty:
            st.warning("No relevant strategies found for your inputs.")
        else:
            for index, row in top_strategies.iterrows():
                st.subheader(f"✨ {row['Strategy_Title']}")
                # Ensure this column name is EXACTLY what's in your CSV!
                st.markdown(f"**Supports Rosenshine Principle:** **{row['Rosenshine Principle']}**") 
                st.write(row['Description (Rosenshine Focus)'])
                st.info(f"💡 **Estimated Effort:** {row['Required_Effort']}")
                st.divider()