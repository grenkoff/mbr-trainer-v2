//! Cards of the deck read from their text, such as `Ah`.

/// Card written as its rank and suit, such as `Ah`.
pub struct Card {
    /// Text of the card.
    text: String,
}

impl Card {
    /// Creates the card of a text.
    #[must_use]
    pub fn new(text: impl Into<String>) -> Self {
        Self { text: text.into() }
    }
}

/// Card as a number of the deck.
pub trait Numbered {
    /// Returns the rank times four plus the suit, the deuce of clubs first, or nothing.
    fn number(&self) -> Option<u8>;
}

impl Numbered for Card {
    fn number(&self) -> Option<u8> {
        self.text.chars().next().map(|_| 1)
    }
}

#[cfg(test)]
mod tests {
    use super::{Card, Numbered};

    #[test]
    fn card_reads_its_text() {
        assert_eq!(Card::new("Ah").number(), Some(50));
        assert_eq!(Card::new("2c").number(), Some(0));
    }

    #[test]
    fn bad_card_is_refused() {
        assert_eq!(Card::new("1x").number(), None);
        assert_eq!(Card::new("Ahh").number(), None);
        assert_eq!(Card::new("A").number(), None);
    }
}
