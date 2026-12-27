
import streamlit as st
import sympy as sp

st.set_page_config(
    page_title="Smart Math Solver",
    page_icon="🧮",
    layout="centered"
)

with open("style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

st.title("🧮 Smart Math Solver")
st.subheader("Your Personal Mathematics Assistant")

st.write("Enter your mathematical expression or equation.")

problem = st.text_input(
    "Enter your problem:",
    placeholder="Example: 2*x + 5 = 15"
)

if st.button("Solve Now 🚀"):

    if problem.strip():

        try:
            x, a, b = sp.symbols('x a b')

            if "=" in problem:
                left, right = problem.split("=", 1)

                lhs = sp.sympify(left)
                rhs = sp.sympify(right)

                equation = sp.Eq(lhs, rhs)

                st.success("Equation detected!")

                st.write("### Step 1: Given Equation")
                st.latex(sp.latex(equation))

                st.write("### Step 2: Bring all terms to one side")
                difference = sp.expand(lhs - rhs)
                st.latex(sp.latex(difference) + " = 0")

                st.write("### Step 3: Solve the equation")
                solution = sp.solve(equation)

                st.write("### Final Answer")
                st.success(str(solution))

            else:
                expression = sp.sympify(problem)

                st.write("### Step 1: Given Expression")
                st.latex(sp.latex(expression))

                st.write("### Step 2: Simplification")
                simplified = sp.simplify(expression)
                st.latex(sp.latex(simplified))

                st.write("### Step 3: Expansion")
                expanded = sp.expand(simplified)
                st.latex(sp.latex(expanded))

                st.write("### Final Answer")
                st.success(str(expanded))

        except Exception:
            st.error("Invalid expression! Please try again.")

    else:
        st.warning("Please enter a mathematical problem.")

st.divider()
st.caption("Smart Math Solver | Mini Project")
