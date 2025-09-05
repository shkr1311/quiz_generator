import streamlit as st
import pandas as pd
import random
import json
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, List, Tuple
import numpy as np

# Set page config
st.set_page_config(
    page_title="Exam Preparation System",
    page_icon="📚",
    layout="wide"
)

# Initialize session state
if 'quiz_data' not in st.session_state:
    st.session_state.quiz_data = {}
if 'student_scores' not in st.session_state:
    st.session_state.student_scores = []
if 'mistake_analysis' not in st.session_state:
    st.session_state.mistake_analysis = []

class QuizGenerator:
    def __init__(self):
        self.sample_questions = {
            'Mathematics': {
                'easy': [
                    {
                        'question': 'What is 15 + 27?',
                        'options': ['42', '41', '43', '40'],
                        'correct': 0,
                        'explanation': '15 + 27 = 42. Simple addition of two-digit numbers.'
                    },
                    {
                        'question': 'What is the area of a rectangle with length 5 and width 3?',
                        'options': ['15', '8', '10', '12'],
                        'correct': 0,
                        'explanation': 'Area = length × width = 5 × 3 = 15 square units.'
                    }
                ],
                'medium': [
                    {
                        'question': 'Solve for x: 3x + 7 = 22',
                        'options': ['5', '4', '6', '3'],
                        'correct': 0,
                        'explanation': '3x + 7 = 22 → 3x = 15 → x = 5'
                    },
                    {
                        'question': 'What is the derivative of x² + 3x?',
                        'options': ['2x + 3', '2x', '3x', 'x + 3'],
                        'correct': 0,
                        'explanation': 'd/dx(x²) = 2x and d/dx(3x) = 3, so the answer is 2x + 3.'
                    }
                ],
                'hard': [
                    {
                        'question': 'Find the integral of 2x + 1 from 0 to 2',
                        'options': ['6', '5', '4', '7'],
                        'correct': 0,
                        'explanation': '∫(2x + 1)dx = x² + x. Evaluating from 0 to 2: (4 + 2) - (0 + 0) = 6'
                    }
                ]
            },
            'Physics': {
                'easy': [
                    {
                        'question': 'What is the unit of force?',
                        'options': ['Newton', 'Joule', 'Watt', 'Pascal'],
                        'correct': 0,
                        'explanation': 'Newton (N) is the SI unit of force, named after Isaac Newton.'
                    }
                ],
                'medium': [
                    {
                        'question': 'A car accelerates from 0 to 20 m/s in 4 seconds. What is its acceleration?',
                        'options': ['5 m/s²', '4 m/s²', '6 m/s²', '3 m/s²'],
                        'correct': 0,
                        'explanation': 'Acceleration = (final velocity - initial velocity) / time = (20 - 0) / 4 = 5 m/s²'
                    }
                ],
                'hard': [
                    {
                        'question': 'What is the escape velocity from Earth?',
                        'options': ['11.2 km/s', '9.8 m/s', '7.9 km/s', '15.6 km/s'],
                        'correct': 0,
                        'explanation': 'Escape velocity from Earth is approximately 11.2 km/s or 11,200 m/s.'
                    }
                ]
            }
        }
    

        all_questions = []
        for diff in difficulties:
            for q in self.sample_questions[topic].get(diff, []):
                q_copy = q.copy()
                q_copy['difficulty'] = diff
                all_questions.append(q_copy)
            
            if all_questions:
                questions.append(random.choice(all_questions))
            else:
                break
        
        return questions[:num_questions]

class MistakeAnalyzer:
    @staticmethod
    def analyze_mistakes(student_responses: List[Dict]) -> List[Dict]:
        """Analyze student mistakes and categorize them"""
        analysis = []
        
        for response in student_responses:
            mistake_type = MistakeAnalyzer.classify_mistake(response)
            suggestion = MistakeAnalyzer.get_suggestion(mistake_type, response)
            
            analysis.append({
                'question': response.get('question', 'Unknown'),
                'student_answer': response.get('student_answer', 'No answer'),
                'correct_answer': response.get('correct_answer', 'Unknown'),
                'mistake_type': mistake_type,
                'suggestion': suggestion
            })
        
        return analysis
    
    @staticmethod
    def classify_mistake(response: Dict) -> str:
        """Classify the type of mistake"""
        # Simple heuristic classification
        student_ans = str(response.get('student_answer', '')).lower()
        correct_ans = str(response.get('correct_answer', '')).lower()
        question = response.get('question', '').lower()
        
        # Check for calculation mistakes (numeric answers)
        if student_ans.replace('.', '').replace('-', '').isdigit() and correct_ans.replace('.', '').replace('-', '').isdigit():
            return "Calculation Mistake"
        
        # Check for conceptual errors
        if any(word in question for word in ['concept', 'principle', 'theory', 'why', 'what is']):
            return "Conceptual Error"
        
        # Default to misunderstanding
        return "Misunderstanding the Question"
    
    @staticmethod
    def get_suggestion(mistake_type: str, response: Dict) -> str:
        """Get targeted suggestion based on mistake type"""
        suggestions = {
            "Calculation Mistake": "Double-check your arithmetic. Consider using a systematic approach and verify each step.",
            "Conceptual Error": "Review the fundamental concepts. Practice with similar problems to strengthen understanding.",
            "Misunderstanding the Question": "Read the question carefully. Identify key terms and what exactly is being asked."
        }
        
        return suggestions.get(mistake_type, "Review the topic thoroughly and practice similar problems.")

class RevisionPlanner:
    @staticmethod
    def create_revision_plan(weak_topics: List[str], scores: Dict) -> Dict:
        """Create a 7-day personalized revision plan"""
        plan = {}
        
        # Prioritize topics by weakness (lowest scores first)
        sorted_topics = sorted(weak_topics, key=lambda x: scores.get(x, 0))
        
        for day in range(1, 8):
            day_plan = {
                'focus_topics': [],
                'practice_activities': [],
                'quick_recap': '',
                'mini_quiz': []
            }
            
            # Assign 1-2 topics per day, cycling through weak topics
            topic_index = (day - 1) % len(sorted_topics)
            primary_topic = sorted_topics[topic_index]
            day_plan['focus_topics'].append(primary_topic)
            
            if len(sorted_topics) > 1:
                secondary_index = (topic_index + 1) % len(sorted_topics)
                secondary_topic = sorted_topics[secondary_index]
                if secondary_topic != primary_topic:
                    day_plan['focus_topics'].append(secondary_topic)
            
            # Generate activities based on topics
            day_plan['practice_activities'] = [
                f"Solve 10-15 {primary_topic} problems from textbook",
                f"Watch educational videos on {primary_topic} concepts",
                f"Create summary notes for {primary_topic}",
                "Take a practice test on covered topics"
            ]
            
            day_plan['quick_recap'] = f"Review key formulas and concepts for {', '.join(day_plan['focus_topics'])}"
            day_plan['mini_quiz'] = f"5-question quiz on {primary_topic}"
            
            plan[f'Day {day}'] = day_plan
        
        return plan

class ExamReadinessPredictor:
    @staticmethod
    def predict_performance(past_scores: List[float], topic_strengths: Dict, topic_weaknesses: Dict) -> Dict:
        """Predict exam performance and suggest focus areas"""
        if not past_scores:
            return {
                'predicted_score': 50,
                'confidence': 'Low',
                'trend': 'Insufficient data',
                'focus_areas': ['Basic fundamentals', 'Practice more tests', 'Time management']
            }
        
        # Calculate trend
        if len(past_scores) >= 2:
            trend = np.polyfit(range(len(past_scores)), past_scores, 1)[0]
        else:
            trend = 0
        
        # Predict score based on recent performance and trend
        recent_avg = np.mean(past_scores[-3:]) if len(past_scores) >= 3 else np.mean(past_scores)
        predicted_score = min(100, max(0, recent_avg + (trend * 2)))
        
        # Determine confidence
        score_variance = np.var(past_scores) if len(past_scores) > 1 else 25
        if score_variance < 50:
            confidence = 'High'
        elif score_variance < 100:
            confidence = 'Medium'
        else:
            confidence = 'Low'
        
        # Identify focus areas (3 weakest topics)
        weak_topics = sorted(topic_weaknesses.items(), key=lambda x: x[1], reverse=True)
        focus_areas = [topic for topic, score in weak_topics[:3]]
        
        if not focus_areas:
            focus_areas = ['Time management', 'Problem-solving speed', 'Accuracy improvement']
        
        return {
            'predicted_score': round(predicted_score, 1),
            'confidence': confidence,
            'trend': 'Improving' if trend > 1 else 'Declining' if trend < -1 else 'Stable',
            'focus_areas': focus_areas
        }

def main():
    st.title("📚 Comprehensive Exam Preparation System")
    st.sidebar.title("Navigation")
    
    # Initialize generators
    quiz_gen = QuizGenerator()
    
    # Sidebar navigation
    feature = st.sidebar.selectbox(
        "Choose Feature:",
        ["Mock Quiz Generator", "Mistake Analysis", "Revision Planner", "Exam Readiness Predictor"]
    )
    
    if feature == "Mock Quiz Generator":
        st.header("🧪 Mock Quiz Generator")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            topic = st.selectbox("Select Topic:", ["Mathematics", "Physics", "Chemistry", "Biology"])
        
        with col2:
            exam_board = st.selectbox("Exam Board/Pattern:", ["CBSE", "ICSE", "State Board", "JEE", "NEET"])
        
        with col3:
            num_questions = st.slider("Number of Questions:", 5, 20, 10)
        
        if st.button("Generate Quiz", type="primary"):
            with st.spinner("Generating quiz..."):
                quiz = quiz_gen.generate_quiz(topic, exam_board, num_questions)
                st.session_state.quiz_data = quiz
        
        if st.session_state.quiz_data:
            st.subheader("📝 Quiz Questions")
            
            for i, q in enumerate(st.session_state.quiz_data):
                with st.expander(f"Question {i+1} ({q['difficulty'].title()})"):
                    st.write(q['question'])
                    
                    selected = st.radio(
                        "Options:",
                        q['options'],
                        key=f"q_{i}",
                        index=None
                    )
                    
                    if st.button(f"Show Answer {i+1}", key=f"ans_{i}"):
                        correct_answer = q['options'][q['correct']]
                        st.success(f"✅ Correct Answer: {correct_answer}")
                        st.info(f"💡 Explanation: {q['explanation']}")
    
    elif feature == "Mistake Analysis":
        st.header("🔍 Mistake Analysis")
        
        st.write("Upload student responses or manually enter incorrect answers for analysis.")
        
        # Sample data input
        with st.form("mistake_form"):
            st.subheader("Enter Student Responses")
            
            num_responses = st.number_input("Number of incorrect responses:", 1, 10, 3)
            
            responses = []
            for i in range(num_responses):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    question = st.text_input(f"Question {i+1}:", key=f"q_text_{i}")
                
                with col2:
                    student_ans = st.text_input(f"Student Answer {i+1}:", key=f"s_ans_{i}")
                
                with col3:
                    correct_ans = st.text_input(f"Correct Answer {i+1}:", key=f"c_ans_{i}")
                
                if question and student_ans and correct_ans:
                    responses.append({
                        'question': question,
                        'student_answer': student_ans,
                        'correct_answer': correct_ans
                    })
            
            if st.form_submit_button("Analyze Mistakes", type="primary"):
                if responses:
                    analysis = MistakeAnalyzer.analyze_mistakes(responses)
                    st.session_state.mistake_analysis = analysis
        
        if st.session_state.mistake_analysis:
            st.subheader("📊 Mistake Analysis Results")
            
            # Create DataFrame for display
            df = pd.DataFrame(st.session_state.mistake_analysis)
            
            # Display summary
            mistake_counts = df['mistake_type'].value_counts()
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig = px.pie(
                    values=mistake_counts.values,
                    names=mistake_counts.index,
                    title="Mistake Types Distribution"
                )
                st.plotly_chart(fig)
            
            with col2:
                st.subheader("Targeted Suggestions")
                for _, row in df.iterrows():
                    st.write(f"**{row['mistake_type']}:**")
                    st.write(f"• {row['suggestion']}")
                    st.write("---")
    
    elif feature == "Revision Planner":
        st.header("📅 Personalized Revision Planner")
        
        with st.form("revision_form"):
            st.subheader("Enter Your Weak Areas")
            
            col1, col2 = st.columns(2)
            
            with col1:
                weak_topics = st.multiselect(
                    "Select weak topics:",
                    ["Algebra", "Calculus", "Geometry", "Statistics", "Mechanics", "Thermodynamics", "Optics", "Organic Chemistry"]
                )
            
            with col2:
                st.write("Enter scores for each topic (0-100):")
                scores = {}
                for topic in weak_topics:
                    scores[topic] = st.slider(f"{topic} score:", 0, 100, 40, key=topic)
            
            if st.form_submit_button("Create Revision Plan", type="primary"):
                if weak_topics:
                    plan = RevisionPlanner.create_revision_plan(weak_topics, scores)
                    
                    st.subheader("📚 Your 7-Day Revision Plan")
                    
                    for day, activities in plan.items():
                        with st.expander(f"{day}: Focus on {', '.join(activities['focus_topics'])}"):
                            st.write("**📖 Practice Activities:**")
                            for activity in activities['practice_activities']:
                                st.write(f"• {activity}")
                            
                            st.write(f"**🔄 Quick Recap:** {activities['quick_recap']}")
                            st.write(f"**🧪 Mini Quiz:** {activities['mini_quiz']}")
    
    elif feature == "Exam Readiness Predictor":
        st.header("🎯 Exam Readiness Predictor")
        
        with st.form("prediction_form"):
            st.subheader("Enter Your Performance Data")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Past Test Scores (%):**")
                scores_input = st.text_area(
                    "Enter scores separated by commas:",
                    placeholder="75, 82, 78, 85, 90"
                )
                
                exam_name = st.selectbox(
                    "Upcoming Exam:",
                    ["JEE Main", "JEE Advanced", "NEET", "CBSE Board", "State Board"]
                )
            
            with col2:
                st.write("**Topic Strengths & Weaknesses:**")
                topics = ["Mathematics", "Physics", "Chemistry", "Biology"]
                topic_scores = {}
                
                for topic in topics:
                    topic_scores[topic] = st.slider(f"{topic} proficiency:", 0, 100, 50, key=f"prof_{topic}")
            
            if st.form_submit_button("Predict Performance", type="primary"):
                try:
                    # Parse scores
                    if scores_input:
                        past_scores = [float(x.strip()) for x in scores_input.split(',') if x.strip()]
                    else:
                        past_scores = []
                    
                    # Separate strengths and weaknesses
                    strengths = {k: v for k, v in topic_scores.items() if v >= 70}
                    weaknesses = {k: v for k, v in topic_scores.items() if v < 70}
                    
                    # Generate prediction
                    prediction = ExamReadinessPredictor.predict_performance(
                        past_scores, strengths, weaknesses
                    )
                    
                    # Display results
                    st.subheader(f"🔮 Prediction for {exam_name}")
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("Predicted Score", f"{prediction['predicted_score']}%")
                    
                    with col2:
                        st.metric("Confidence Level", prediction['confidence'])
                    
                    with col3:
                        st.metric("Performance Trend", prediction['trend'])
                    
                    # Focus areas
                    st.subheader("🎯 Top 3 Focus Areas")
                    for i, area in enumerate(prediction['focus_areas'], 1):
                        st.write(f"{i}. **{area}**")
                    
                    # Visualization
                    if past_scores:
                        fig = go.Figure()
                        fig.add_trace(go.Scatter(
                            x=list(range(1, len(past_scores) + 1)),
                            y=past_scores,
                            mode='lines+markers',
                            name='Past Scores',
                            line=dict(color='blue')
                        ))
                        
                        # Add prediction point
                        fig.add_trace(go.Scatter(
                            x=[len(past_scores) + 1],
                            y=[prediction['predicted_score']],
                            mode='markers',
                            name='Predicted Score',
                            marker=dict(color='red', size=12)
                        ))
                        
                        fig.update_layout(
                            title="Score Trend and Prediction",
                            xaxis_title="Test Number",
                            yaxis_title="Score (%)",
                            yaxis=dict(range=[0, 100])
                        )
                        
                        st.plotly_chart(fig)
                
                except ValueError:
                    st.error("Please enter valid scores separated by commas.")

    # Footer
    st.sidebar.markdown("---")
    st.sidebar.info("💡 **Tips for Success:**\n- Practice regularly\n- Analyze your mistakes\n- Focus on weak areas\n- Take timed tests")

if __name__ == "__main__":
    main()