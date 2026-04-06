use pyo3::prelude::*;

/// Minimal struct with `dict` to reproduce the __dict__ dealloc leak.
#[pyclass(dict)]
struct Leaky {
    #[pyo3(get)]
    value: i64,
}

#[pymethods]
impl Leaky {
    #[new]
    fn new(value: i64) -> Self {
        Leaky { value }
    }
}

#[pymodule]
fn pyo3_dict_leak(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<Leaky>()?;
    Ok(())
}
