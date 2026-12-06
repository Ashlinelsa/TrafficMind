
import streamlit as st
import plotly.graph_objects as go
import pandas as pd

from streamlit_autorefresh import st_autorefresh

from environment.traffic_simulator import TrafficSimulator
from environment.intersection import Vehicle
from agent.traffic_agent import TrafficAgent


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="TrafficMind | Intelligent Traffic Agent",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
    .main {
        background-color: #f5f7fb;
    }

    .block-container {
        padding-top: 1.5rem;
    }

    .metric-card {
        background: white;
        padding: 16px;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
    }

    .decision-card {
        background: #eef5ff;
        padding: 18px;
        border-radius: 12px;
        border-left: 5px solid #2563eb;
    }

    .emergency-card {
        background: #fff1f2;
        padding: 18px;
        border-radius: 12px;
        border-left: 5px solid #dc2626;
    }

    h1 {
        color: #172554;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE INITIALIZATION
# --------------------------------------------------

def initialize_session():

    if "simulator" not in st.session_state:

        st.session_state.simulator = TrafficSimulator(
            arrival_rates={
                 "North": 0.08,
                 "South": 0.08,
                 "East": 0.08,
                 "West": 0.08
            },
            emergency_probability=0.025,
            seed=42
        )

        st.session_state.agent = TrafficAgent(
            st.session_state.simulator
        )

        st.session_state.running = False
        st.session_state.step_count = 0
        st.session_state.event_log = []
        st.session_state.emergency_injected = False


initialize_session()

simulator = st.session_state.simulator
agent = st.session_state.agent


# --------------------------------------------------
# VEHICLE VISUALIZATION
# --------------------------------------------------

def create_intersection_figure():

    fig = go.Figure()

    # Vertical road
    fig.add_shape(
        type="rect",
        x0=40,
        x1=60,
        y0=0,
        y1=100,
        fillcolor="#374151",
        line=dict(width=0),
        layer="below"
    )

    # Horizontal road
    fig.add_shape(
        type="rect",
        x0=0,
        x1=100,
        y0=40,
        y1=60,
        fillcolor="#374151",
        line=dict(width=0),
        layer="below"
    )

    # Lane markings
    for y in [45, 55]:

        fig.add_shape(
            type="line",
            x0=0,
            x1=40,
            y0=y,
            y1=y,
            line=dict(
                color="white",
                width=1,
                dash="dash"
            )
        )

        fig.add_shape(
            type="line",
            x0=60,
            x1=100,
            y0=y,
            y1=y,
            line=dict(
                color="white",
                width=1,
                dash="dash"
            )
        )

    for x in [45, 55]:

        fig.add_shape(
            type="line",
            x0=x,
            x1=x,
            y0=0,
            y1=40,
            line=dict(
                color="white",
                width=1,
                dash="dash"
            )
        )

        fig.add_shape(
            type="line",
            x0=x,
            x1=x,
            y0=60,
            y1=100,
            line=dict(
                color="white",
                width=1,
                dash="dash"
            )
        )

    # Direction labels
    fig.add_annotation(
        x=50,
        y=96,
        text="NORTH",
        showarrow=False,
        font=dict(size=13, color="white")
    )

    fig.add_annotation(
        x=50,
        y=4,
        text="SOUTH",
        showarrow=False,
        font=dict(size=13, color="white")
    )

    fig.add_annotation(
        x=96,
        y=50,
        text="EAST",
        showarrow=False,
        font=dict(size=13, color="white")
    )

    fig.add_annotation(
        x=4,
        y=50,
        text="WEST",
        showarrow=False,
        font=dict(size=13, color="white")
    )

    # --------------------------------------------------
    # TRAFFIC SIGNALS
    # --------------------------------------------------

    signal_positions = {
        "North": (50, 65),
        "South": (50, 35),
        "East": (65, 50),
        "West": (35, 50)
    }

    signal_x = []
    signal_y = []
    signal_colors = []
    signal_text = []

    signal_state = agent.signal_controller.state
    active_direction = agent.signal_controller.active_direction

    for direction, (x, y) in signal_positions.items():

        signal_x.append(x)
        signal_y.append(y)

        if direction == active_direction:

            if signal_state == "GREEN":
                color = "#22c55e"

            elif signal_state == "YELLOW":
                color = "#eab308"

            else:
                color = "#ef4444"

        else:
            color = "#ef4444"

        signal_colors.append(color)
        signal_text.append(direction)

    # --------------------------------------------------
    # WAITING VEHICLES
    # --------------------------------------------------

    vehicle_x = []
    vehicle_y = []
    vehicle_colors = []
    vehicle_text = []
    vehicle_symbols = []

    queues = simulator.intersection.queues

    for direction, queue in queues.items():

        for index, vehicle in enumerate(queue):

            progress = index / max(len(queue), 1)

            if direction == "North":
                x = 47
                y = 95 - progress * 20

            elif direction == "South":
                x = 53
                y = 5 + progress * 20

            elif direction == "East":
                x = 95 - progress * 20
                y = 53

            else:
                x = 5 + progress * 20
                y = 47

            vehicle_x.append(x)
            vehicle_y.append(y)

            vehicle_colors.append(
                "#ef4444"
                if vehicle.is_emergency
                else "#38bdf8"
            )

            vehicle_symbols.append(
                "star"
                if vehicle.is_emergency
                else "circle"
            )

            vehicle_text.append(
                f"Vehicle {vehicle.vehicle_id}"
                + (
                    " - EMERGENCY"
                    if vehicle.is_emergency
                    else ""
                )
            )

    # Draw waiting vehicles
    if vehicle_x:

        fig.add_trace(
            go.Scatter(
                x=vehicle_x,
                y=vehicle_y,
                mode="markers",
                marker=dict(
                    size=14,
                    color=vehicle_colors,
                    symbol=vehicle_symbols,
                    line=dict(
                        color="white",
                        width=1
                    )
                ),
                text=vehicle_text,
                hovertemplate="%{text}<extra></extra>",
                name="Waiting Vehicles"
            )
        )

    # --------------------------------------------------
        # --------------------------------------------------
    # MOVING VEHICLES
    # --------------------------------------------------

    for vehicle in simulator.moving_vehicles:

        progress = (
            vehicle["progress"]
            / simulator.VEHICLE_TRAVEL_STEPS
        )

        direction = vehicle["direction"]

        # North to South: travel across the complete road
        if direction == "North":
            x = 47
            y = 95 - progress * 90

        # South to North
        elif direction == "South":
            x = 53
            y = 5 + progress * 90

        # East to West
        elif direction == "East":
            x = 95 - progress * 90
            y = 53

        # West to East
        else:
            x = 5 + progress * 90
            y = 47

        color = (
            "#ef4444"
            if vehicle["is_emergency"]
            else "#38bdf8"
        )

        symbol = (
            "star"
            if vehicle["is_emergency"]
            else "circle"
        )

        fig.add_trace(
            go.Scatter(
                x=[x],
                y=[y],
                mode="markers",
                marker=dict(
                    size=14,
                    color=color,
                    symbol=symbol,
                    line=dict(
                        color="white",
                        width=1
                    )
                ),
                text=[
                    f"Moving Vehicle {vehicle['vehicle_id']}"
                ],
                hovertemplate="%{text}<extra></extra>",
                showlegend=False
            )
        )

    # --------------------------------------------------
    # DRAW TRAFFIC SIGNALS LAST
    # --------------------------------------------------

    fig.add_trace(
        go.Scatter(
            x=signal_x,
            y=signal_y,
            mode="markers+text",
            marker=dict(
                size=22,
                color=signal_colors,
                line=dict(
                    color="white",
                    width=2
                )
            ),
            text=signal_text,
            textposition="top center",
            textfont=dict(
                color="white",
                size=11
            ),
            name="Traffic Signals",
            hovertemplate="%{text} signal<extra></extra>"
        )
    )

    # --------------------------------------------------
    # CHART LAYOUT
    # --------------------------------------------------

    fig.update_layout(
        height=600,
        margin=dict(
            l=10,
            r=10,
            t=20,
            b=10
        ),
        plot_bgcolor="#f5f7fb",
        paper_bgcolor="#f5f7fb",
        showlegend=False,
        xaxis=dict(
            range=[0, 100],
            visible=False,
            fixedrange=True
        ),
        yaxis=dict(
            range=[0, 100],
            visible=False,
            fixedrange=True,
            scaleanchor="x",
            scaleratio=1
        )
    )

    return fig


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.title("🚦 TrafficMind")

st.markdown(
    "**Intelligent Adaptive Traffic Management Agent**"
)

st.caption(
    "Autonomous traffic monitoring, intelligent signal "
    "selection and emergency priority management."
)

st.divider()


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("⚙️ Simulation Controls")

simulation_speed = st.sidebar.select_slider(
    "Simulation speed",
    options=[250, 500, 750, 1000, 1500],
    value=750,
    format_func=lambda x: f"{x} ms"
)

st.sidebar.markdown("---")

st.sidebar.subheader("Traffic Generation")

arrival_multiplier = st.sidebar.slider(
    "Traffic intensity",
    min_value=0.5,
    max_value=2.0,
    value=1.0,
    step=0.1
)

st.sidebar.subheader("Emergency Vehicles")

if st.sidebar.button(
    "🚑 Inject Emergency Vehicle",
    use_container_width=True
):

    directions = ["North", "South", "East", "West"]

    selected_direction = directions[
        st.session_state.step_count % 4
    ]

    emergency = Vehicle(
        vehicle_id=(
            simulator.vehicle_generator.next_vehicle_id
        ),
        direction=selected_direction,
        is_emergency=True
    )

    simulator.intersection.add_vehicle(emergency)

    simulator.vehicle_generator.next_vehicle_id += 1

    st.session_state.event_log.append(
        f"Emergency vehicle introduced on "
        f"{selected_direction} road."
    )

    st.rerun()


st.sidebar.markdown("---")

st.sidebar.subheader("Simulation Actions")

col_start, col_pause = st.sidebar.columns(2)

if col_start.button(
    "▶ Start",
    use_container_width=True
):

    st.session_state.running = True
    st.rerun()


if col_pause.button(
    "⏸ Pause",
    use_container_width=True
):

    st.session_state.running = False
    st.rerun()


if st.sidebar.button(
    "⏭ Single Step",
    use_container_width=True
):

    st.session_state.running = False

    result = agent.step()

    st.session_state.step_count += 1

    st.session_state.event_log.append(
        f"Step {st.session_state.step_count}: "
        f"Phase = {result['signal_state']}, "
        f"Direction = {result['signal_direction']}"
    )

    st.rerun()


if st.sidebar.button(
    "↻ Reset Simulation",
    use_container_width=True
):

    st.session_state.simulator = TrafficSimulator(
        arrival_rates={
            "North": 0.45,
            "South": 0.35,
            "East": 0.30,
            "West": 0.25
        },
        emergency_probability=0.025,
        seed=42
    )

    st.session_state.agent = TrafficAgent(
        st.session_state.simulator
    )

    st.session_state.running = False
    st.session_state.step_count = 0
    st.session_state.event_log = []
    st.session_state.emergency_injected = False

    st.rerun()


# --------------------------------------------------
# AUTOMATIC SIMULATION
# --------------------------------------------------

if st.session_state.running:

    st_autorefresh(
        interval=simulation_speed,
        limit=None,
        key="traffic_refresh"
    )

    rates = {
        "North": 0.45,
        "South": 0.35,
        "East": 0.30,
        "West": 0.25
    }

    simulator.vehicle_generator.update_arrival_rates(
        {
            direction: min(
                1.0,
                rate * arrival_multiplier
            )
            for direction, rate in rates.items()
        }
    )

    result = agent.step()

    st.session_state.step_count += 1

    if result["generated"]:

        st.session_state.event_log.append(
            f"Step {result['time']}: "
            f"{len(result['generated'])} new vehicle(s) arrived."
        )

    if result["departed"] is not None:

        st.session_state.event_log.append(
            f"Step {result['time']}: "
            f"Vehicle {result['departed']} departed "
            f"from {result['signal']}."
        )

    if result["departed_emergency"]:

        st.session_state.event_log.append(
            f"Step {result['time']}: "
            f"Emergency vehicle processed."
        )

    st.session_state.event_log = (
        st.session_state.event_log[-30:]
    )


# --------------------------------------------------
# PERFORMANCE METRICS
# --------------------------------------------------

state = simulator.get_current_state()

queue_lengths = state["queues"]

total_waiting = sum(queue_lengths.values())

moving_count = len(simulator.moving_vehicles)

total_processed = state["total_processed"]

total_generated = state["total_generated"]

average_waiting = state["average_waiting_time"]

signal_state = agent.signal_controller.state

active_direction = agent.signal_controller.active_direction

if signal_state == "GREEN":

    active_signal = active_direction

elif signal_state == "YELLOW":

    active_signal = f"{active_direction} (Yellow)"

else:

    active_signal = "All Red"


st.subheader("📊 Live Traffic Overview")

m1, m2, m3, m4, m5 = st.columns(5)

m1.metric(
    "Vehicles Waiting",
    total_waiting
)

m2.metric(
    "Vehicles Moving",
    moving_count
)

m3.metric(
    "Vehicles Processed",
    total_processed
)

m4.metric(
    "Vehicles Generated",
    total_generated
)

m5.metric(
    "Average Waiting Time",
    f"{average_waiting:.1f} ticks"
)


# --------------------------------------------------
# MAIN INTERSECTION
# --------------------------------------------------

st.divider()

left, right = st.columns([1.5, 1])

with left:

    st.subheader("🚘 Live Intersection")

    st.plotly_chart(
        create_intersection_figure(),
        use_container_width=True,
        config={
            "displayModeBar": False
        }
    )

    st.caption(
        "Blue: Normal vehicles | "
        "Red stars: Emergency vehicles | "
        "Vehicles move through the intersection "
        "over simulation steps."
    )


with right:

    st.subheader("🚦 Traffic Signal Status")

    signal_state = agent.signal_controller.state

    active_direction = agent.signal_controller.active_direction

    for direction in ["North", "South", "East", "West"]:

        if direction == active_direction:

            if signal_state == "GREEN":

                signal_icon = "🟢"

            elif signal_state == "YELLOW":

                signal_icon = "🟡"

            else:

                signal_icon = "🔴"

        else:

            signal_icon = "🔴"

        st.markdown(
            f"**{signal_icon} {direction}**"
        )

        st.progress(
            min(
                queue_lengths[direction] / 20,
                1.0
            )
        )

        st.caption(
            f"Queue: {queue_lengths[direction]} vehicles"
        )

    st.divider()

    if signal_state == "GREEN":

        st.success(
            f"GREEN: {active_direction}"
        )

    elif signal_state == "YELLOW":

        st.warning(
            f"YELLOW: {active_direction}"
        )

    else:

        st.error(
            "ALL RED – Intersection clearance"
        )

    st.metric(
        "Signal Phase",
        signal_state
    )

    st.metric(
        "Simulation Time",
        f"{simulator.simulation_time} ticks"
    )


# --------------------------------------------------
# AGENT DECISION
# --------------------------------------------------

st.divider()

st.subheader("🧠 AI Agent Decision")

decision = agent.last_decision

if decision:

    if decision["decision_type"] == "Emergency Priority":

        st.markdown(
            f"""
            <div class="emergency-card">
                <h3>🚑 Emergency Priority Activated</h3>
                <p>{decision['reason']}</p>
                <b>Selected Road:</b> {decision['direction']}<br>
                <b>Signal Duration:</b>
                {decision['green_duration']} ticks
            </div>
            """,
            unsafe_allow_html=True
        )

    else:

        st.markdown(
            f"""
            <div class="decision-card">
                <h3>🤖 Adaptive Traffic Decision</h3>
                <p>{decision['reason']}</p>
                <b>Selected Road:</b> {decision['direction']}<br>
                <b>Green Duration:</b>
                {decision['green_duration']} ticks
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("**Congestion scores**")

    score_df = pd.DataFrame(
        {
            "Road": list(decision["scores"].keys()),
            "Priority Score": list(decision["scores"].values())
        }
    )

    st.bar_chart(
        score_df.set_index("Road")
    )

else:

    st.info(
        "Start the simulation or select Single Step "
        "to activate the intelligent agent."
    )


# --------------------------------------------------
# PERFORMANCE AND EVENT LOGS
# --------------------------------------------------

st.divider()

st.subheader("📈 Simulation Performance")

history = simulator.get_history()

if history:

    history_df = pd.DataFrame(history)

    chart_df = history_df[
        [
            "time",
            "total_vehicles",
            "total_processed"
        ]
    ].set_index("time")

    st.line_chart(chart_df)

else:

    st.info(
        "Performance data will appear after simulation begins."
    )


st.subheader("📋 Agent Event Log")

if st.session_state.event_log:

    for event in reversed(
        st.session_state.event_log[-10:]
    ):

        st.write("•", event)

else:

    st.caption("No events recorded yet.")


st.divider()

st.caption(
    "TrafficMind | Intelligent Adaptive Traffic Management Agent | "
    "Python + Streamlit"
)
