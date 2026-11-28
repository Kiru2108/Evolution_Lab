import streamlit as st
import numpy as np

# =====================================
# 1. PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Evolution Lab",
    page_icon="🧬",
    layout="centered"
)

st.title("🧬 Evolution Lab: Find the Optimum!")

st.write(
    "Use Evolutionary Strategies to find the best solution."
)

st.info(
    "Objective: Minimise the fitness function f(x) = x². "
    "The closer x gets to 0, the better your solution."
)

st.warning(
    "How to play: Click 'Generate Next Mutation' to try a random new x. "
    "If its fitness is lower, it is accepted; if not, it is rejected. "
    "Keep clicking until x is close to 0!"
)


# =====================================
# 2. RANDOM INITIALIZATION
# =====================================

def create_new_game():

    st.session_state.x = float(
        np.random.uniform(-10, 10)
    )

    st.session_state.initial_x = st.session_state.x

    st.session_state.sigma = float(
        np.random.uniform(0.5, 2.0)
    )

    st.session_state.initial_sigma = st.session_state.sigma

    st.session_state.generation = 0

    st.session_state.attempts = 0

    st.session_state.successes = 0

    st.session_state.history = []

    # NEW: stores details of the latest mutation
    st.session_state.last = None


# =====================================
# 3. INITIALIZE GAME SESSION
# =====================================

if "x" not in st.session_state:
    create_new_game()

# Safety: make sure "last" exists (in case of an older session)
if "last" not in st.session_state:
    st.session_state.last = None


# =====================================
# 4. FITNESS CALCULATION
# =====================================

def calculate_fitness(x):

    return x ** 2


# =====================================
# 5. GAUSSIAN MUTATION
# 6. SURVIVOR SELECTION
# 7. 1/5 SUCCESS RULE
# =====================================

def perform_mutation():

    # Get current solution and mutation step size
    x = st.session_state.x
    sigma = st.session_state.sigma

    # Generate Gaussian random noise
    noise = np.random.normal(0, sigma)

    # Create new offspring
    new_x = x + noise

    # Calculate fitness
    current_fitness = calculate_fitness(x)
    new_fitness = calculate_fitness(new_x)

    # Check whether the mutation is successful
    success = new_fitness < current_fitness

    # NEW: save details of this mutation for the explanation box
    st.session_state.last = {
        "x": x,
        "noise": noise,
        "new_x": new_x,
        "f_old": current_fitness,
        "f_new": new_fitness,
        "success": success
    }

    # Survivor selection
    if success:

        st.session_state.x = new_x
        st.session_state.successes += 1

    # Count mutation attempts
    st.session_state.attempts += 1

    rule_message = "No adjustment yet."

    # Apply 1/5 Success Rule after every 5 attempts
    if st.session_state.attempts == 5:

        success_ratio = st.session_state.successes / 5

        if success_ratio > 0.2:

            st.session_state.sigma *= 1.2
            rule_message = "Sigma increased."

        elif success_ratio < 0.2:

            st.session_state.sigma /= 1.2
            rule_message = "Sigma decreased."

        else:

            rule_message = "Sigma remains unchanged."

        # Reset counters for the next group of 5 attempts
        st.session_state.attempts = 0
        st.session_state.successes = 0

    # Update generation number
    st.session_state.generation += 1

    # Save mutation history
    st.session_state.history.append({

        "Generation": st.session_state.generation,

        "New Solution": round(new_x, 4),

        "New Fitness": round(new_fitness, 4),

        "Result": "Accepted" if success else "Rejected",

        "Current Solution": round(st.session_state.x, 4),

        "Current Fitness": round(
            calculate_fitness(st.session_state.x), 4
        ),

        "Sigma": round(st.session_state.sigma, 4),

        "1/5 Rule": rule_message

    })


# =====================================
# 8. RESTART GAME
# =====================================

def restart_game():

    # Remember the original starting values
    x = st.session_state.initial_x
    sigma = st.session_state.initial_sigma

    # Reset game data
    create_new_game()

    # Restore the original starting values
    st.session_state.x = x
    st.session_state.initial_x = x

    st.session_state.sigma = sigma
    st.session_state.initial_sigma = sigma


# NEW: run 5 mutations in one click (one full 1/5-rule cycle)
def run_five():

    for _ in range(5):
        perform_mutation()


# =====================================
# 9. GAME BUTTONS
# =====================================

st.divider()

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.button(
        "Generate Next Mutation",
        on_click=perform_mutation,
        use_container_width=True
    )

with col2:

    st.button(
        "Run 5 Mutations",
        on_click=run_five,
        use_container_width=True
    )

with col3:

    st.button(
        "Restart Game",
        on_click=restart_game,
        use_container_width=True
    )

with col4:

    st.button(
        "New Random Game",
        on_click=create_new_game,
        use_container_width=True
    )


# =====================================
# 10. CURRENT GAME STATUS
# =====================================

st.divider()

st.header("📊 Current Game Status")

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Current Solution (x)",
        round(st.session_state.x, 4)
    )

with col2:

    st.metric(
        "Current Fitness",
        round(calculate_fitness(st.session_state.x), 4)
    )

with col3:

    st.metric(
        "Mutation Step Size (σ)",
        round(st.session_state.sigma, 4)
    )

# NEW: win message when x is very close to 0
if abs(st.session_state.x) < 0.1:

    st.success(
        f"🎉 Congratulations! You found the optimum in "
        f"{st.session_state.generation} generations. "
        f"x = {st.session_state.x:.4f} is very close to 0!"
    )
    st.balloons()


# =====================================
# 10.5 LAST MUTATION EXPLAINED (NEW)
# =====================================

last = st.session_state.last

if last:

    st.divider()

    st.subheader("🔍 Last Mutation Explained")

    st.write(
        f"x' = {last['x']:.3f} + ({last['noise']:.3f}) "
        f"= {last['new_x']:.3f}"
    )

    st.write(
        f"f(x) = {last['f_old']:.3f}  vs  "
        f"f(x') = {last['f_new']:.3f}"
    )

    if last["success"]:
        st.success("Offspring is better → Accepted")
    else:
        st.error("Offspring is worse → Rejected")


# =====================================
# 11. 1/5 SUCCESS RULE PROGRESS
# =====================================

st.divider()

st.subheader("🎯 1/5 Success Rule Progress")

st.write(
    f"Mutation attempts in current group: "
    f"{st.session_state.attempts}/5"
)

st.write(
    f"Successful mutations: "
    f"{st.session_state.successes}"
)

st.progress(
    st.session_state.attempts / 5
)


# =====================================
# 12. MUTATION HISTORY
# =====================================

st.divider()

st.header("📜 Mutation History")

if st.session_state.history:

    st.dataframe(
        st.session_state.history,
        use_container_width=True,
        hide_index=True
    )

    # =================================
    # 13. FITNESS PROGRESS CHART
    # =================================

    st.subheader("📈 Fitness Progress")

    fitness_values = [
        calculate_fitness(st.session_state.initial_x)
    ]

    for item in st.session_state.history:

        fitness_values.append(
            item["Current Fitness"]
        )

    st.line_chart(fitness_values)

else:

    st.write(
        "No mutations yet. "
        "Click Generate Next Mutation to begin!"
    )


# =====================================
# 14. FINAL GAME INFORMATION
# =====================================

st.divider()

st.caption(
    "Evolution Lab | Evolutionary Strategies (1+1)-ES"
)

st.caption(
    "Keep generating mutations to find a solution closer to x = 0."
)
