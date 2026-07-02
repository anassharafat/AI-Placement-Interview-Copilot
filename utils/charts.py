import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

def create_gauge_chart(score: int, title: str, accent_color: str = "#3b82f6") -> go.Figure:
    """Creates a premium speedometer gauge chart for score displays."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        title={'text': title, 'font': {'size': 16, 'color': '#64748b'}},
        gauge={
            'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "#94a3b8"},
            'bar': {'color': accent_color},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "#e2e8f0",
            'steps': [
                {'range': [0, 50], 'color': '#fef2f2'},
                {'range': [50, 80], 'color': '#fffbeb'},
                {'range': [80, 100], 'color': '#f0fdf4'}
            ],
            'threshold': {
                'line': {'color': "green", 'width': 4},
                'thickness': 0.75,
                'value': 80
            }
        }
    ))
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=20, r=20, t=40, b=20),
        height=220
    )
    return fig

def create_radar_chart(skills: dict, title: str) -> go.Figure:
    """Creates a radar chart showing skill proficiency profile."""
    if not skills:
        skills = {"Coding": 50, "System Design": 50, "Behavioral": 50}
        
    categories = list(skills.keys())
    values = list(skills.values())
    # Loop back to close radar loop
    categories.append(categories[0])
    values.append(values[0])
    
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        fillcolor='rgba(59, 130, 246, 0.2)',
        line=dict(color='#3b82f6', width=2),
        name='Proficiency'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100], tickfont=dict(size=8)),
            angularaxis=dict(tickfont=dict(size=9))
        ),
        showlegend=False,
        title={'text': title, 'font': {'size': 14, 'color': '#475569'}, 'x': 0.5},
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=40, r=40, t=40, b=40),
        height=280
    )
    return fig

def create_timeline_chart(phases: list) -> go.Figure:
    """Creates a horizontal timeline chart representing placement roadmap phases."""
    if not phases:
        return go.Figure()
        
    data = []
    for phase in phases:
        data.append(dict(
            Task=phase.get("phase_name", "Phase"),
            Start=phase.get("start_date", "2026-07-01"),
            Finish=phase.get("end_date", "2026-08-01"),
            Resource=phase.get("duration", "30 Days")
        ))
        
    df = pd.DataFrame(data)
    fig = px.timeline(
        df, 
        x_start="Start", 
        x_end="Finish", 
        y="Task", 
        color="Resource",
        title="Preparation Phase Timeline"
    )
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=20, r=20, t=40, b=20),
        height=250,
        legend_title_text='Pacing'
    )
    return fig

def create_trend_chart(dates: list, scores: list, title: str) -> go.Figure:
    """Creates a line chart showing progress scores trending over time."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates, 
        y=scores, 
        mode='lines+markers',
        line=dict(color='#10b981', width=3),
        marker=dict(size=8, color='#047857'),
        fill='tozeroy',
        fillcolor='rgba(16, 185, 129, 0.1)'
    ))
    
    fig.update_layout(
        title={'text': title, 'font': {'size': 14, 'color': '#475569'}},
        xaxis=dict(showgrid=True, gridcolor='#e2e8f0'),
        yaxis=dict(showgrid=True, gridcolor='#e2e8f0', range=[0, 105]),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=20, r=20, t=40, b=20),
        height=220
    )
    return fig

def create_leetcode_bar(solved: dict) -> go.Figure:
    """Creates a colored bar chart for solved LeetCode categories."""
    categories = ["Easy", "Medium", "Hard"]
    values = [solved.get("Easy", 0), solved.get("Medium", 0), solved.get("Hard", 0)]
    colors = ["#22c55e", "#eab308", "#ef4444"]
    
    fig = go.Figure(data=[go.Bar(
        x=categories,
        y=values,
        marker_color=colors,
        width=0.4
    )])
    
    fig.update_layout(
        title={'text': "LeetCode Questions Solved", 'font': {'size': 14, 'color': '#475569'}, 'x': 0.5},
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor='#f1f5f9'),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=20, r=20, t=40, b=20),
        height=220
    )
    return fig

def create_languages_pie(languages: dict) -> go.Figure:
    """Creates a custom colors pie chart showing repositories languages distribution."""
    if not languages:
        languages = {"Python": 1}
        
    labels = list(languages.keys())
    values = list(languages.values())
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=.4,
        marker=dict(colors=px.colors.qualitative.Pastel)
    )])
    
    fig.update_layout(
        title={'text': "Language Breakdown", 'font': {'size': 14, 'color': '#475569'}, 'x': 0.5},
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=20, r=20, t=40, b=20),
        height=220
    )
    return fig
