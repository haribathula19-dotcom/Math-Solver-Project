
import streamlit as st
import sympy as sp

st.set_page_config(
    page_title="Smart Math Solver",
    page_icon="🧮",
    layout="centered"
)

# Load Black and Gold CSS
with open("style.css", encoding="utf-8") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )

# App Heading
st.title("🧮 Smart Math Solver")
st.subheader("Your Personal Mathematics Assistant")

st.write(
    "Enter your mathematical expression or equation."
)

# User Input
problem = st.text_input(
    "Enter your problem:",
    placeholder="Example: 2*x + 5 = 15"
)

if st.button("Solve Now 🚀"):

    if problem.strip():

        try:
            # Equation Solving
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

                st.latex(
                    sp.latex(difference) + " = 0"
                )

                variables = list(
                    lhs.free_symbols | rhs.free_symbols
                )

                if len(variables) == 1:

                    x = variables[0]
                    poly = sp.Poly(difference, x)

                    if poly.degree() == 1:

                        coefficient = poly.coeff_monomial(x)
                        constant = poly.coeff_monomial(1)

                        st.write(
                            "### Step 3: Move the constant"
                        )

                        new_constant = -constant

                        st.latex(
                            sp.latex(coefficient * x)
                            + " = "
                            + sp.latex(new_constant)
                        )

                        st.write(
                            "### Step 4: Divide by the coefficient"
                        )

                        answer = sp.simplify(
                            new_constant / coefficient
                        )

                        st.latex(
                            sp.latex(x)
                            + " = "
                            + sp.latex(answer)
                        )

                        st.write("### Final Answer")

                        st.success(
                            f"{x} = {answer}"
                        )

                    else:

                        st.write(
                            "### Step 3: Solve the equation"
                        )

                        solution = sp.solve(equation, x)

                        st.write("### Final Answer")
                        st.success(str(solution))

                else:

                    st.write(
                        "### Step 3: Solve the equation"
                    )

                    solution = sp.solve(equation)

                    st.write("### Final Answer")
                    st.success(str(solution))

            # Expression Solving
            else:

                expression = sp.sympify(problem)

                st.write("### Step 1: Given Expression")

                st.latex(
                    sp.latex(expression)
                )

                st.write("### Step 2: Simplification")

                simplified = sp.simplify(expression)

                st.latex(
                    sp.latex(simplified)
                )

                st.write("### Step 3: Expansion")

                expanded = sp.expand(simplified)

                st.latex(
                    sp.latex(expanded)
                )

                st.write("### Final Answer")

                st.success(str(expanded))

        except Exception:

            st.error(
                "Invalid expression! Please try again."
            )

    else:

        st.warning(
            "Please enter a mathematical problem."
        )

st.divider()

st.caption(
    "Smart Math Solver | Mini Project"
)
