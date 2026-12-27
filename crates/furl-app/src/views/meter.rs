//! How much of the PC a job takes: a name, a thin bar and a number.
use std::cell::{Cell, RefCell};
use std::rc::Rc;

use crate::base::geom::*;
use crate::gfx::canvas::Canvas;
use crate::gfx::text::Type;
use crate::gfx::theme::Tok;
use crate::ui::anim::*;
use crate::ui::widget::*;

const NAME: f32 = 30.0;
const NUMBER: f32 = 50.0;
const BAR: f32 = 5.0;

pub struct Meter {
    base: Base,
    name: &'static str,
    number: RefCell<String>,
    /// From 0 to 1.
    share: Cell<Fade>,
}
impl Meter {
    pub const HEIGHT: f32 = 18.0;
    pub fn new(name: &'static str) -> Rc<Self> {
        let number = RefCell::new("-".into());
        Rc::new_cyclic(|me| Self { base: Base::new(me), name, number, share: Cell::default() })
    }
    pub fn set(&self, share: f64, number: String) {
        self.share.go_with(share.clamp(0.0, 1.0) as f32, self.now(), 0.25, Ease::Linear);
        *self.number.borrow_mut() = number;
        self.repaint();
    }
}
impl Widget for Meter {
    fn base(&self) -> &Base {
        &self.base
    }
    fn paint(&self, c: &Canvas) {
        let mut r = self.rect();
        c.text(r.cut_left(NAME, 6.0), self.name, Type::Caption, c[Tok::Text2]);
        c.text(r.cut_right(NUMBER, 8.0), &self.number.borrow(), Type::Caption.end().tabular(), c[Tok::Text1]);
        let bar = r.middle(r.w, BAR);
        c.fill(bar, c[Tok::Text3].alpha(0.28), BAR / 2.0);
        let share = c.follow(&self.share);
        if share > 0.0 {
            c.fill(rect(bar.x, bar.y, (bar.w * share).max(BAR), BAR), c[Tok::Text2], BAR / 2.0);
        }
    }
    /// For its tooltip.
    fn takes_mouse(&self) -> bool {
        true
    }
    fn role(&self) -> Role {
        Role::Progress
    }
    fn label(&self) -> String {
        self.name.into()
    }
    fn value(&self) -> String {
        self.number.borrow().clone()
    }
}
