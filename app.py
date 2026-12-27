
import streamlit as st
import sympy as sp

st.set_page_config(
    page_title="Smart Math Solver",
    page_icon="🧮",
    layout="centered"
)

# Load Black and Gold Theme
with open("style.css", encoding="utf-8") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )

# Initialize History
if "history" not in st.session_state:
    st.session_state.history = []

# App Heading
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
            steps = []
            solution_text = ""

            # EQUATION SOLVING
            if "=" in problem:

                left, right = problem.split("=", 1)

                lhs = sp.sympify(left)
                rhs = sp.sympify(right)

                equation = sp.Eq(lhs, rhs)

                steps.append(("Step 1: Given Equation", sp.latex(equation)))

                difference = sp.expand(lhs - rhs)

                steps.append((
                    "Step 2: Bring all terms to one side",
                    sp.latex(difference) + " = 0"
                ))

                variables = list(lhs.free_symbols | rhs.free_symbols)

                if len(variables) == 1:

                    x = variables[0]
                    poly = sp.Poly(difference, x)
                    degree = poly.degree()

                    # LINEAR EQUATION
                    if degree == 1:

                        coefficient = poly.coeff_monomial(x)
                        constant = poly.coeff_monomial(1)

                        steps.append((
                            "Step 3: Move the constant",
                            sp.latex(coefficient*x) + " = " + sp.latex(-constant)
                        ))

                        answer = sp.simplify(-constant / coefficient)

                        steps.append((
                            "Step 4: Divide by the coefficient",
                            sp.latex(x) + " = " + sp.latex(answer)
                        ))

                        solution_text = f"{x} = {answer}"

                    # QUADRATIC EQUATION
                    elif degree == 2:

                        factorized = sp.factor(difference)
                        solutions = sp.solve(equation, x)

                        if factorized != difference and len(solutions) == 2:

                            steps.append((
                                "Step 3: Factorisation",
                                sp.latex(factorized) + " = 0"
                            ))

                            steps.append((
                                "Step 4: Equate each factor to zero",
                                "Each factor is set equal to zero."
                            ))

                            for factor in sp.Mul.make_args(factorized):
                                if factor.has(x):
                                    steps.append((
                                        "Factor",
                                        sp.latex(factor) + " = 0"
                                    ))

                        else:

                            a = poly.coeff_monomial(x**2)
                            b = poly.coeff_monomial(x)
                            c = poly.coeff_monomial(1)

                            steps.append((
                                "Step 3: Apply Quadratic Formula",
                                r"x = \frac{-b \pm \sqrt{b^2-4ac}}{2a}"
                            ))

                            steps.append((
                                "Step 4: Substitute the values",
                                r"x = \frac{-("
                                + sp.latex(b)
                                + r") \pm \sqrt{("
                                + sp.latex(b)
                                + r")^2-4("
                                + sp.latex(a)
                                + r")("
                                + sp.latex(c)
                                + r")}}{2("
                                + sp.latex(a)
                                + r")}"
                            ))

                        for value in solutions:
                            steps.append((
                                "Solution",
                                sp.latex(x) + " = " + sp.latex(value)
                            ))

                        solution_text = str(solutions)

                    else:

                        solutions = sp.solve(equation, x)

                        steps.append((
                            "Step 3: Solve the equation",
                            str(solutions)
                        ))

                        solution_text = str(solutions)

                else:

                    solutions = sp.solve(equation)

                    steps.append((
                        "Step 3: Solve the equation",
                        str(solutions)
                    ))

                    solution_text = str(solutions)

            # EXPRESSION SOLVING
            else:

                expression = sp.sympify(problem)

                steps.append((
                    "Step 1: Given Expression",
                    sp.latex(expression)
                ))

                simplified = sp.simplify(expression)

                steps.append((
                    "Step 2: Simplification",
                    sp.latex(simplified)
                ))

                expanded = sp.expand(simplified)

                steps.append((
                    "Step 3: Expansion",
                    sp.latex(expanded)
                ))

                solution_text = str(expanded)

            # DISPLAY STEPS
            st.success("Solution generated successfully!")

            for heading, content in steps:

                st.write(f"### {heading}")

                try:
                    st.latex(content)
                except Exception:
                    st.write(content)

            st.write("### Final Answer")
            st.success(solution_text)

            # SAVE COMPLETE SOLUTION TO HISTORY
            st.session_state.history.insert(
                0,
                {
                    "problem": problem,
                    "answer": solution_text,
                    "steps": steps
                }
            )

        except Exception:

            st.error(
                "Invalid expression! Please try again."
            )

    else:

        st.warning("Please enter a mathematical problem.")

# SOLUTION HISTORY
st.divider()

st.title("📚 Solution History")

if st.session_state.history:

    st.write("Your previously solved problems:")

    if st.button("🗑️ Clear History"):

        st.session_state.history = []
        st.rerun()

    for index, item in enumerate(st.session_state.history, start=1):

        with st.expander(
            f"Problem {index}: {item['problem']}"
        ):

            st.write("**Question:**")
            st.code(item["problem"])

            st.write("**Complete Step-by-Step Solution:**")

            for heading, content in item["steps"]:

                st.write(f"**{heading}**")

                try:
                    st.latex(content)
                except Exception:
                    st.write(content)

            st.write("**Final Answer:**")
            st.success(item["answer"])

else:

    st.info(
        "No previous solutions yet. Solve a problem to see your history!"
    )

st.divider()
st.caption("Smart Math Solver | Mini Project")
