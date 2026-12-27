
import streamlit as st
import sympy as sp

st.set_page_config(
    page_title="Smart Math Solver",
    page_icon="🧮",
    layout="centered"
)

st.title("🧮 Smart Math Solver")
st.subheader("Solve mathematical problems easily!")

st.write("Enter your mathematical expression or equation below.")

problem = st.text_input(
    "Enter your problem:",
    placeholder="Example: 2*x + 5 = 15"
)

if st.button("Solve Now 🚀"):

    if problem.strip():

        try:
            x, a, b = sp.symbols('x a b')

            if "=" in problem:
                left, right = problem.split("=")

                equation = sp.Eq(
                    sp.sympify(left),
                    sp.sympify(right)
                )

                st.success("Equation detected!")

                st.write("### Step 1: Given Equation")
                st.latex(sp.latex(equation))

                st.write("### Step 2: Solving")
                solution = sp.solve(equation)

                st.write("### Step 3: Final Answer")
                st.success(str(solution))

            else:
                expression = sp.sympify(problem)

                st.write("### Step 1: Given Expression")
                st.latex(sp.latex(expression))

                simplified = sp.simplify(expression)
                expanded = sp.expand(expression)

                st.write("### Step 2: Simplification")
                st.latex(sp.latex(simplified))

                st.write("### Step 3: Expansion")
                st.latex(sp.latex(expanded))

                st.write("### Final Answer")
                st.success(str(expanded))

        except Exception:
            st.error(
                "Invalid mathematical expression. Please try again."
            )

    else:
        st.warning("Please enter a mathematical problem.")

st.divider()

st.caption("Smart Math Solver | Mini Project")
