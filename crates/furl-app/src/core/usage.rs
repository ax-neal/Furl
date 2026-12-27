//! What a job takes of the PC, for the meters while it runs.
use crate::ui::host::Load;

/// Seconds between two numbers for the processors. More often they would only flicker.
const PACE: f64 = 0.25;
/// Until there is a first one.
const FIRST: f64 = 0.1;

#[derive(Clone, Copy, Debug, Default)]
pub struct Usage {
    /// When somebody has looked the last time, and what there was.
    seen: Option<(f64, Load)>,
    /// Seconds, and how much of them all processors together have worked, since the last number.
    span: (f64, f64),
    /// The share of all processors, from 0 to 1.
    pub processors: Option<f64>,
    /// Bytes.
    pub memory: u64,
}
impl Usage {
    /// `now`: seconds of the clock of the window. Returns whether there are new numbers to show.
    pub fn look(&mut self, now: f64, load: Load) -> bool {
        self.memory = load.memory;
        let Some((then, before)) = self.seen.replace((now, load)) else { return true };
        let time = (now - then).max(0.0);
        let work = (load.worked - before.worked).max(0.0) / f64::from(load.processors.max(1));
        self.span = (self.span.0 + time, self.span.1 + work);
        if self.span.0 < if self.processors.is_some() { PACE } else { FIRST } {
            return false;
        }
        let (time, work) = std::mem::take(&mut self.span);
        self.processors = Some((work / time).min(1.0));
        true
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn numbers() {
        let load = |worked: f64, memory: u64| Load { worked, processors: 4, memory, memory_total: 1000 };
        let mut u = Usage::default();
        assert!(u.look(10.0, load(100.0, 50)) && u.processors.is_none());
        // two of four processors, looked at sixty times a second
        let mut told = 0;
        for i in 1..=60u32 {
            let t = f64::from(i) / 60.0;
            told += u32::from(u.look(10.0 + t, load(100.0 + 2.0 * t, 50 + u64::from(i))));
        }
        assert!((3..=5).contains(&told), "{told} numbers in a second");
        assert!((u.processors.unwrap() - 0.5).abs() < 0.01 && u.memory == 110);
        // the first number after that still has some of the work in it
        assert!(u.look(12.0, load(102.0, 60)) && u.processors.unwrap() < 0.12 && u.memory == 60);
        assert!(u.look(12.3, load(102.0, 60)) && u.processors == Some(0.0));
        // all of them, and a bit more than that because clocks are not exact
        u.look(12.8, load(104.2, 60));
        assert_eq!(u.processors, Some(1.0));
    }
}
