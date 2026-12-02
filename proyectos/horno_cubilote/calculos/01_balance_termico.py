import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")


@app.cell
def _(Me):
    Me


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Memoria de cálculo
    $\frac{1}{2} \Huge \eta \nabla \rho \zeta \epsilon$
    > Erase una vez


    *Alternativas*

    Alternativas

    **Alternativas📘**

    $$\Huge \alpha$$
    """)


@app.cell
def _():
    1+2


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
 
    """)


if __name__ == "__main__":
    app.run()
