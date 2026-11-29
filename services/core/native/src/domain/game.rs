//! Push/fold at a final table without overcalls, solved by fictitious play.

use crate::domain::square::Square;
use crate::domain::table::Table;

/// What the cards of the classes do against each other.
pub struct Deck {
    /// Pairs of combos without a shared card, for every two classes.
    pairs: Square,
    /// Heads-up equity of the row against the column.
    wins: Square,
    /// Chance that the row and the column tie.
    ties: Square,
    /// Number of combos of every class.
    combos: Vec<f64>,
}

impl Deck {
    /// Creates the deck from its tables.
    #[must_use]
    pub const fn new(pairs: Square, wins: Square, ties: Square, combos: Vec<f64>) -> Self {
        Self {
            pairs,
            wins,
            ties,
            combos,
        }
    }
}

/// Hand of a final table about to be played as push/fold.
pub struct Spot {
    /// Table and its values.
    table: Table,
    /// Cards of the classes.
    deck: Deck,
    /// Whether the first player is all-in from posting and so always plays.
    forced: bool,
}

impl Spot {
    /// Creates a spot.
    #[must_use]
    pub const fn new(table: Table, deck: Deck, forced: bool) -> Self {
        Self {
            table,
            deck,
            forced,
        }
    }
}

/// Decision of one player at one node: shove or fold, or call or fold.
pub struct Decision {
    /// The opener, then the caller for a call.
    key: Vec<usize>,
    /// How often every class plays.
    play: Vec<f64>,
    /// Value of playing every class, in buy-ins.
    gain: Vec<f64>,
    /// Value of folding, in buy-ins.
    fold: f64,
}

impl Decision {
    /// Creates a decision.
    #[must_use]
    pub const fn new(key: Vec<usize>, play: Vec<f64>, gain: Vec<f64>, fold: f64) -> Self {
        Self {
            key,
            play,
            gain,
            fold,
        }
    }
}

/// Decision as a solution shows it.
pub trait Choice {
    /// Returns the opener, then the caller for a call.
    fn key(&self) -> &[usize];
    /// Returns how often every class plays.
    fn play(&self) -> &[f64];
    /// Returns the value of playing every class.
    fn gain(&self) -> &[f64];
    /// Returns the value of folding.
    fn fold(&self) -> f64;
}

impl Choice for Decision {
    fn key(&self) -> &[usize] {
        &self.key
    }

    fn play(&self) -> &[f64] {
        &self.play
    }

    fn gain(&self) -> &[f64] {
        &self.gain
    }

    fn fold(&self) -> f64 {
        self.fold
    }
}

/// Spot that has an equilibrium.
pub trait Equilibrium {
    /// Returns every decision of the equilibrium: the shoves, then the calls.
    fn solve(&self) -> Vec<Decision>;
}

impl Equilibrium for Spot {
    fn solve(&self) -> Vec<Decision> {
        let unused = (
            &self.table,
            &self.deck.pairs,
            &self.deck.wins,
            &self.deck.ties,
            &self.deck.combos,
            self.forced,
        );
        drop(unused);
        Vec::new()
    }
}

#[cfg(test)]
mod tests {
    use super::{Choice, Deck, Equilibrium, Spot};
    use crate::domain::cards::{Classes, Grid};
    use crate::domain::icm::Prizes;
    use crate::domain::table::{Bounties, Table};
    use crate::domain::tables::{Embedded, Showdowns};

    type Expected = (
        &'static [usize],
        f64,
        f64,
        &'static [(&'static str, f64, f64)],
    );

    fn deck() -> Deck {
        Deck::new(
            Grid.pairs(),
            Embedded.wins(),
            Embedded.ties(),
            Grid.combos(),
        )
    }

    fn spot(stacks: &[f64], posted: &[f64], bounty: f64, future: bool) -> Spot {
        let table = Table::new(
            stacks.to_vec(),
            posted.to_vec(),
            Prizes::new(vec![4.0, 3.0, 2.0]),
            Bounties::new(bounty, future),
        );
        Spot::new(table, deck(), false)
    }

    fn assert_matches(spot: &Spot, expected: &[Expected]) {
        let decisions = spot.solve();
        let combos = Grid.combos();
        for (key, range, fold, hands) in expected {
            let found = decisions.iter().find(|decision| decision.key() == *key);
            assert!(found.is_some(), "no decision {key:?}");
            let Some(decision) = found else { continue };
            let share: f64 = decision
                .play()
                .iter()
                .zip(&combos)
                .map(|(play, count)| play * count)
                .sum::<f64>()
                / 13.26;
            assert!(
                (share - range).abs() < 0.5,
                "{key:?}: range {share} instead of {range}"
            );
            assert!(
                (decision.fold() - fold).abs() < 1e-3,
                "{key:?}: fold {} instead of {fold}",
                decision.fold()
            );
            for (label, play, gain) in *hands {
                let class = Grid.class(label).unwrap_or(0);
                assert!(
                    (decision.play()[class] - play).abs() < 0.05,
                    "{key:?} {label}: plays {}",
                    decision.play()[class]
                );
                assert!(
                    (decision.gain()[class] - gain).abs() < 1e-3,
                    "{key:?} {label}: gains {}",
                    decision.gain()[class]
                );
            }
        }
    }

    #[test]
    fn first_player_all_in_from_posting_always_plays() {
        let table = Table::new(
            vec![800.0, 20000.0, 6000.0, 9000.0],
            vec![800.0, 175.0, 175.0, 1575.0],
            Prizes::new(vec![4.0, 3.0, 2.0]),
            Bounties::new(0.945, true),
        );
        let decisions = Spot::new(table, deck(), true).solve();
        let opener = decisions.iter().find(|decision| decision.key() == [0]);
        assert!(opener.is_some_and(|decision| {
            decision
                .play()
                .iter()
                .all(|&play| (play - 1.0).abs() < 1e-12)
        }));
    }

    #[test]
    fn heads_up_matches_the_old_solver() {
        let expected: &[Expected] = &[
            (
                &[0, 1],
                69.092264,
                3.602950000,
                &[
                    ("AA", 1.000000, 4.322839968),
                    ("KQs", 1.000000, 3.962496626),
                    ("A5o", 1.000000, 3.854548422),
                    ("T9s", 1.000000, 3.759296656),
                    ("72o", 0.000000, 3.487529604),
                    ("22", 1.000000, 3.761543357),
                    ("K9o", 1.000000, 3.853547836),
                    ("Q7s", 1.000000, 3.779535573),
                ],
            ),
            (
                &[0],
                75.425355,
                4.069750000,
                &[
                    ("AA", 1.000000, 4.590227234),
                    ("KQs", 1.000000, 4.343997974),
                    ("A5o", 1.000000, 4.267154086),
                    ("T9s", 1.000000, 4.191659613),
                    ("72o", 0.000000, 4.005237107),
                    ("22", 1.000000, 4.202236912),
                    ("K9o", 1.000000, 4.265443728),
                    ("Q7s", 1.000000, 4.209330937),
                ],
            ),
        ];
        assert_matches(
            &spot(&[9000.0, 6000.0], &[750.0, 1350.0], 0.945, true),
            expected,
        );
    }

    #[test]
    fn three_matches_the_old_solver() {
        let expected: &[Expected] = &[
            (
                &[0, 1],
                24.481172,
                3.431525344,
                &[
                    ("AA", 1.000000, 4.354072406),
                    ("KQs", 1.000000, 3.663337023),
                    ("A5o", 1.000000, 3.476088973),
                    ("T9s", 0.000000, 3.321503661),
                    ("72o", 0.000000, 2.857558058),
                    ("22", 0.000000, 3.335556572),
                    ("K9o", 1.000000, 3.460598509),
                    ("Q7s", 0.000000, 3.298152023),
                ],
            ),
            (
                &[0, 2],
                39.191100,
                3.119560445,
                &[
                    ("AA", 1.000000, 4.073133563),
                    ("KQs", 1.000000, 3.464089914),
                    ("A5o", 1.000000, 3.298145762),
                    ("T9s", 1.000000, 3.162883299),
                    ("72o", 0.000000, 2.754362800),
                    ("22", 1.000000, 3.175815037),
                    ("K9o", 1.000000, 3.285101525),
                    ("Q7s", 1.000000, 3.142231170),
                ],
            ),
            (
                &[0],
                60.376753,
                4.053006144,
                &[
                    ("AA", 1.000000, 4.691810018),
                    ("KQs", 1.000000, 4.296288004),
                    ("A5o", 1.000000, 4.212756247),
                    ("T9s", 1.000000, 4.138431382),
                    ("72o", 0.000000, 3.970729021),
                    ("22", 1.000000, 4.199444581),
                    ("K9o", 1.000000, 4.160885279),
                    ("Q7s", 1.000000, 4.102122958),
                ],
            ),
            (
                &[1, 2],
                60.764336,
                3.091294437,
                &[
                    ("AA", 1.000000, 4.097711595),
                    ("KQs", 1.000000, 3.550579878),
                    ("A5o", 1.000000, 3.402099597),
                    ("T9s", 1.000000, 3.284498539),
                    ("72o", 0.000000, 2.822809650),
                    ("22", 1.000000, 3.225362651),
                    ("K9o", 1.000000, 3.396921854),
                    ("Q7s", 1.000000, 3.302422760),
                ],
            ),
            (
                &[1],
                89.119045,
                3.365629007,
                &[
                    ("AA", 1.000000, 4.247658454),
                    ("KQs", 1.000000, 3.842211142),
                    ("A5o", 1.000000, 3.720603676),
                    ("T9s", 1.000000, 3.583584782),
                    ("72o", 0.000000, 3.315781352),
                    ("22", 1.000000, 3.637027803),
                    ("K9o", 1.000000, 3.709613785),
                    ("Q7s", 1.000000, 3.606031016),
                ],
            ),
        ];
        assert_matches(
            &spot(
                &[12000.0, 8000.0, 7000.0],
                &[150.0, 750.0, 1350.0],
                0.945,
                true,
            ),
            expected,
        );
    }

    #[test]
    fn three_icm_matches_the_old_solver() {
        let expected: &[Expected] = &[
            (
                &[0, 1],
                7.089088,
                2.926096936,
                &[
                    ("AA", 1.000000, 3.325080253),
                    ("KQs", 0.000003, 2.867084016),
                    ("A5o", 0.000000, 2.776271566),
                    ("T9s", 0.000000, 2.677082779),
                    ("72o", 0.000000, 2.467887587),
                    ("22", 0.000000, 2.727319863),
                    ("K9o", 0.000000, 2.731109592),
                    ("Q7s", 0.000000, 2.672027033),
                ],
            ),
            (
                &[0, 2],
                16.535468,
                2.724060445,
                &[
                    ("AA", 1.000000, 3.198188205),
                    ("KQs", 1.000000, 2.783117640),
                    ("A5o", 0.000018, 2.698837763),
                    ("T9s", 0.000000, 2.611181923),
                    ("72o", 0.000000, 2.422549922),
                    ("22", 0.000000, 2.657333321),
                    ("K9o", 0.000007, 2.659864767),
                    ("Q7s", 0.000000, 2.606795853),
                ],
            ),
            (
                &[0],
                40.952955,
                3.289185868,
                &[
                    ("AA", 1.000000, 3.411044687),
                    ("KQs", 1.000000, 3.317499213),
                    ("A5o", 0.999998, 3.302160025),
                    ("T9s", 0.999998, 3.301687331),
                    ("72o", 0.000000, 3.267403519),
                    ("22", 0.999998, 3.305360430),
                    ("K9o", 0.999963, 3.292585897),
                    ("Q7s", 0.999952, 3.292821596),
                ],
            ),
            (
                &[1, 2],
                46.834342,
                2.695794437,
                &[
                    ("AA", 1.000000, 3.253651999),
                    ("KQs", 1.000000, 2.915442909),
                    ("A5o", 1.000000, 2.820453165),
                    ("T9s", 1.000000, 2.738783203),
                    ("72o", 0.000000, 2.476817336),
                    ("22", 1.000000, 2.724664365),
                    ("K9o", 1.000000, 2.817064700),
                    ("Q7s", 1.000000, 2.749621131),
                ],
            ),
            (
                &[1],
                77.245470,
                2.858129007,
                &[
                    ("AA", 1.000000, 3.193584386),
                    ("KQs", 1.000000, 3.025097923),
                    ("A5o", 1.000000, 2.979069870),
                    ("T9s", 1.000000, 2.919630402),
                    ("72o", 0.000000, 2.826244921),
                    ("22", 1.000000, 2.947337274),
                    ("K9o", 1.000000, 2.969302293),
                    ("Q7s", 1.000000, 2.914499263),
                ],
            ),
        ];
        assert_matches(
            &spot(
                &[12000.0, 8000.0, 7000.0],
                &[150.0, 750.0, 1350.0],
                0.0,
                false,
            ),
            expected,
        );
    }

    #[test]
    fn four_matches_the_old_solver() {
        let expected: &[Expected] = &[
            (
                &[0, 1],
                11.161395,
                4.019280172,
                &[
                    ("AA", 1.000000, 5.362466161),
                    ("KQs", 0.999991, 4.064049440),
                    ("A5o", 0.000000, 3.796617212),
                    ("T9s", 0.000000, 3.652244977),
                    ("72o", 0.000000, 3.182466593),
                    ("22", 0.000000, 3.799581227),
                    ("K9o", 0.000000, 3.671345323),
                    ("Q7s", 0.000000, 3.571918983),
                ],
            ),
            (
                &[0, 2],
                5.429861,
                2.615051322,
                &[
                    ("AA", 1.000000, 3.751222520),
                    ("KQs", 0.000000, 2.284992252),
                    ("A5o", 0.000000, 2.010098672),
                    ("T9s", 0.000000, 1.808848062),
                    ("72o", 0.000000, 1.269225395),
                    ("22", 0.000000, 1.972851912),
                    ("K9o", 0.000000, 1.831867773),
                    ("Q7s", 0.000000, 1.715269278),
                ],
            ),
            (
                &[0, 3],
                15.621998,
                1.579024133,
                &[
                    ("AA", 1.000000, 2.852496449),
                    ("KQs", 1.000000, 1.732731434),
                    ("A5o", 0.000002, 1.513527019),
                    ("T9s", 0.000000, 1.372899444),
                    ("72o", 0.000000, 0.963908880),
                    ("22", 0.000000, 1.498961765),
                    ("K9o", 0.000001, 1.389983623),
                    ("Q7s", 0.000000, 1.302414715),
                ],
            ),
            (
                &[0],
                29.461407,
                3.287408043,
                &[
                    ("AA", 1.000000, 3.820316940),
                    ("KQs", 1.000000, 3.372577833),
                    ("A5o", 0.999997, 3.299084903),
                    ("T9s", 0.999996, 3.319365870),
                    ("72o", 0.000000, 3.157181849),
                    ("22", 0.999997, 3.315476648),
                    ("K9o", 0.000013, 3.275262825),
                    ("Q7s", 0.000013, 3.281431497),
                ],
            ),
            (
                &[1, 2],
                10.407241,
                2.638361814,
                &[
                    ("AA", 1.000000, 3.666027401),
                    ("KQs", 1.000000, 2.722268618),
                    ("A5o", 0.000000, 2.476547464),
                    ("T9s", 0.000000, 2.273595656),
                    ("72o", 0.000000, 1.473063422),
                    ("22", 0.000000, 2.150550952),
                    ("K9o", 0.000000, 2.464369489),
                    ("Q7s", 0.000000, 2.304498254),
                ],
            ),
            (
                &[1, 3],
                48.268870,
                1.602197234,
                &[
                    ("AA", 1.000000, 2.777823640),
                    ("KQs", 1.000000, 2.060089544),
                    ("A5o", 1.000000, 1.870518274),
                    ("T9s", 1.000000, 1.718147352),
                    ("72o", 0.000000, 1.109772074),
                    ("22", 1.000000, 1.627303951),
                    ("K9o", 1.000000, 1.863269791),
                    ("Q7s", 1.000000, 1.740886760),
                ],
            ),
            (
                &[1],
                90.517262,
                3.983767486,
                &[
                    ("AA", 1.000000, 4.684487657),
                    ("KQs", 1.000000, 4.307688847),
                    ("A5o", 1.000000, 4.208440635),
                    ("T9s", 1.000000, 4.134539965),
                    ("72o", 0.000000, 3.955914408),
                    ("22", 1.000000, 4.185600046),
                    ("K9o", 1.000000, 4.193048044),
                    ("Q7s", 1.000000, 4.118855567),
                ],
            ),
            (
                &[2, 3],
                61.945815,
                1.541073845,
                &[
                    ("AA", 1.000000, 2.866644790),
                    ("KQs", 1.000000, 2.131845599),
                    ("A5o", 1.000000, 1.940408442),
                    ("T9s", 1.000000, 1.802582361),
                    ("72o", 0.000000, 1.155527102),
                    ("22", 1.000000, 1.687114434),
                    ("K9o", 1.000000, 1.939376720),
                    ("Q7s", 1.000000, 1.816899400),
                ],
            ),
            (
                &[2],
                96.120215,
                2.494144030,
                &[
                    ("AA", 1.000000, 3.664635629),
                    ("KQs", 1.000000, 3.147854976),
                    ("A5o", 1.000000, 2.991523382),
                    ("T9s", 1.000000, 2.815161468),
                    ("72o", 0.000000, 2.469953193),
                    ("22", 1.000000, 2.880513185),
                    ("K9o", 1.000000, 2.979105528),
                    ("Q7s", 1.000000, 2.849164564),
                ],
            ),
        ];
        assert_matches(
            &spot(
                &[12500.0, 18000.0, 9350.0, 6150.0],
                &[150.0, 150.0, 750.0, 1350.0],
                0.945,
                true,
            ),
            expected,
        );
    }
}
