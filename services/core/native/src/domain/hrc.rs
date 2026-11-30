//! Final table of the HRC model: push/fold with the next hand valuing the end of this one.

use crate::domain::fgs::Next;
use crate::domain::game::{Deck, Spot};
use crate::domain::seating::{Arrangement, Blinds, Placed, Seating};
use crate::domain::table::{Prized, Table};

/// Hand of the HRC model by the stacks before posting, in preflop order.
pub struct Hrc {
    /// Chips of every player before posting, in preflop order.
    stacks: Vec<f64>,
    /// Antes and blinds of the hand.
    blinds: Blinds,
    /// Prizes and bounties of the table.
    prized: Prized,
    /// Cards of the classes.
    deck: Deck,
}

impl Hrc {
    /// Creates the hand of the model.
    #[must_use]
    pub const fn new(stacks: Vec<f64>, blinds: Blinds, prized: Prized, deck: Deck) -> Self {
        Self {
            stacks,
            blinds,
            prized,
            deck,
        }
    }
}

/// Hand that the solver can take as a spot.
pub trait Model {
    /// Returns the spot with the preflop seat of every player in it, or nothing when two players are all-in from posting.
    fn spot(&self) -> Option<(Spot, Vec<usize>)>;
}

impl Model for Hrc {
    fn spot(&self) -> Option<(Spot, Vec<usize>)> {
        let arranged = Seating::new(self.stacks.clone(), self.blinds).arranged()?;
        let seats = arranged.order().to_vec();
        let next = Next::new(
            self.prized.clone(),
            seats.clone(),
            self.blinds,
            self.deck.clone(),
        );
        let table = Table::new(
            seats.iter().map(|&seat| self.stacks[seat]).collect(),
            arranged.posted().to_vec(),
            Box::new(next),
        );
        Some((
            Spot::new(table, self.deck.clone(), arranged.forced()),
            seats,
        ))
    }
}

#[cfg(test)]
mod tests {
    use super::{Hrc, Model};
    use crate::domain::cards::{Classes, Grid};
    use crate::domain::game::{Choice, Deck, Equilibrium};
    use crate::domain::icm::Prizes;
    use crate::domain::seating::Blinds;
    use crate::domain::table::{Bounties, Prized};
    use crate::domain::tables::{Embedded, Showdowns};

    type Expected = (
        &'static [usize],
        f64,
        f64,
        &'static [(&'static str, f64, f64)],
    );

    fn hrc(stacks: &[f64], blinds: Blinds) -> Hrc {
        let deck = Deck::new(
            Grid.pairs(),
            Embedded.wins(),
            Embedded.ties(),
            Grid.combos(),
        );
        let prized = Prized::new(Prizes::new(vec![4.0, 3.0, 2.0]), Bounties::new(0.945, true));
        Hrc::new(stacks.to_vec(), blinds, prized, deck)
    }

    fn assert_matches(model: &Hrc, seats: &[usize], expected: &[Expected]) {
        let found = model.spot();
        assert!(found.is_some(), "no spot");
        let Some((spot, order)) = found else { return };
        assert_eq!(order, seats);
        let decisions = spot.solve();
        let combos = Grid.combos();
        for (key, range, fold, hands) in expected {
            let found = decisions.iter().find(|decision| decision.key() == *key);
            assert!(found.is_some(), "no decision {key:?}");
            let Some(decision) = found else { continue };
            let played = decision.play().iter().zip(&combos);
            let share = played.map(|(play, count)| play * count).sum::<f64>() / 13.26;
            assert!((share - range).abs() < 0.5, "{key:?} {share}");
            assert!((decision.fold() - fold).abs() < 1e-3, "{key:?}");
            for (label, play, gain) in *hands {
                let class = Grid.class(label).unwrap_or(0);
                let (played, gained) = (decision.play()[class], decision.gain()[class]);
                assert!((played - play).abs() < 0.05, "{key:?} {label} {played}");
                assert!((gained - gain).abs() < 1e-3, "{key:?} {label} {gained}");
            }
        }
    }

    #[test]
    fn heads_up_matches_the_hrc_model_of_the_old_solver() {
        let model = hrc(&[9000.0, 6000.0], Blinds::new(600.0, 1200.0, 150.0));
        assert_matches(&model, &[0, 1], FGS_HEADS_UP);
    }

    #[test]
    fn three_handed_matches_the_hrc_model_of_the_old_solver() {
        let model = hrc(
            &[12000.0, 8000.0, 7000.0],
            Blinds::new(600.0, 1200.0, 150.0),
        );
        assert_matches(&model, &[0, 1, 2], FGS_THREE);
    }

    #[test]
    fn four_handed_matches_the_hrc_model_of_the_old_solver() {
        let stacks = [12500.0, 18000.0, 9350.0, 6150.0];
        let model = hrc(&stacks, Blinds::new(600.0, 1200.0, 150.0));
        assert_matches(&model, &[0, 1, 2, 3], FGS_FOUR);
    }

    #[test]
    fn player_all_in_from_posting_matches_the_hrc_model_of_the_old_solver() {
        let stacks = [20000.0, 6000.0, 800.0, 9000.0];
        let model = hrc(&stacks, Blinds::new(700.0, 1400.0, 175.0));
        assert_matches(&model, &[2, 0, 1, 3], FGS_FORCED);
    }

    #[test]
    fn two_players_all_in_from_posting_give_no_spot() {
        let stacks = [20000.0, 100.0, 800.0, 9000.0];
        let model = hrc(&stacks, Blinds::new(700.0, 1400.0, 175.0));
        assert!(model.spot().is_none());
    }

    /// Decisions of the old solver at the spot `fgs_heads_up` of the HRC model.
    const FGS_HEADS_UP: &[Expected] = &[
        (
            &[0, 1],
            68.827,
            3.611_647,
            &[
                ("AA", 1.000, 4.323_996),
                ("KQs", 1.000, 3.965_895),
                ("A5o", 1.000, 3.860_006),
                ("T9s", 1.000, 3.768_398),
                ("72o", 0.000, 3.492_066),
                ("22", 1.000, 3.763_431),
                ("K9o", 1.000, 3.858_683),
                ("Q7s", 1.000, 3.787_497),
            ],
        ),
        (
            &[0],
            77.530,
            4.062_539,
            &[
                ("AA", 1.000, 4.585_933),
                ("KQs", 1.000, 4.340_206),
                ("A5o", 1.000, 4.263_743),
                ("T9s", 1.000, 4.188_634),
                ("72o", 0.000, 4.002_924),
                ("22", 1.000, 4.199_092),
                ("K9o", 1.000, 4.261_853),
                ("Q7s", 1.000, 4.205_725),
            ],
        ),
    ];

    /// Decisions of the old solver at the spot `fgs_three` of the HRC model.
    const FGS_THREE: &[Expected] = &[
        (
            &[0, 1],
            27.301,
            3.478_476,
            &[
                ("AA", 1.000, 4.403_414),
                ("KQs", 1.000, 3.732_007),
                ("A5o", 1.000, 3.540_428),
                ("T9s", 0.000, 3.383_172),
                ("72o", 0.000, 2.895_649),
                ("22", 0.000, 3.376_503),
                ("K9o", 1.000, 3.534_455),
                ("Q7s", 0.000, 3.386_703),
            ],
        ),
        (
            &[0, 2],
            50.830,
            3.083_596,
            &[
                ("AA", 1.000, 4.104_873),
                ("KQs", 1.000, 3.516_345),
                ("A5o", 1.000, 3.347_892),
                ("T9s", 1.000, 3.210_697),
                ("72o", 0.000, 2.783_690),
                ("22", 1.000, 3.205_235),
                ("K9o", 1.000, 3.343_052),
                ("Q7s", 1.000, 3.213_488),
            ],
        ),
        (
            &[0],
            68.929,
            3.953_344,
            &[
                ("AA", 1.000, 4.755_611),
                ("KQs", 1.000, 4.299_046),
                ("A5o", 1.000, 4.193_542),
                ("T9s", 1.000, 4.083_251),
                ("72o", 0.000, 3.867_039),
                ("22", 1.000, 4.153_585),
                ("K9o", 1.000, 4.144_562),
                ("Q7s", 1.000, 4.058_267),
            ],
        ),
        (
            &[1, 2],
            69.230,
            3.078_993,
            &[
                ("AA", 1.000, 4.236_072),
                ("KQs", 1.000, 3.645_844),
                ("A5o", 1.000, 3.479_710),
                ("T9s", 1.000, 3.344_940),
                ("72o", 0.000, 2.857_143),
                ("22", 1.000, 3.300_908),
                ("K9o", 1.000, 3.475_737),
                ("Q7s", 1.000, 3.367_517),
            ],
        ),
        (
            &[1],
            85.218,
            3.413_250,
            &[
                ("AA", 1.000, 4.346_644),
                ("KQs", 1.000, 3.918_360),
                ("A5o", 1.000, 3.785_968),
                ("T9s", 1.000, 3.656_392),
                ("72o", 0.000, 3.339_285),
                ("22", 1.000, 3.686_525),
                ("K9o", 1.000, 3.783_533),
                ("Q7s", 1.000, 3.686_036),
            ],
        ),
    ];

    /// Decisions of the old solver at the spot `fgs_four` of the HRC model.
    const FGS_FOUR: &[Expected] = &[
        (
            &[0, 1],
            10.694,
            4.092_954,
            &[
                ("AA", 1.000, 5.363_904),
                ("KQs", 0.951, 4.092_933),
                ("A5o", 0.000, 3.850_779),
                ("T9s", 0.000, 3.706_977),
                ("72o", 0.000, 3.235_258),
                ("22", 0.000, 3.844_072),
                ("K9o", 0.000, 3.720_963),
                ("Q7s", 0.000, 3.625_255),
            ],
        ),
        (
            &[0, 2],
            5.430,
            2.691_463,
            &[
                ("AA", 1.000, 3.831_372),
                ("KQs", 0.000, 2.333_540),
                ("A5o", 0.000, 2.078_237),
                ("T9s", 0.000, 1.868_867),
                ("72o", 0.000, 1.304_622),
                ("22", 0.000, 2.028_064),
                ("K9o", 0.000, 1.886_890),
                ("Q7s", 0.000, 1.769_775),
            ],
        ),
        (
            &[0, 3],
            16.502,
            1.572_670,
            &[
                ("AA", 1.000, 2.840_582),
                ("KQs", 1.000, 1.727_026),
                ("A5o", 0.000, 1.530_111),
                ("T9s", 0.000, 1.383_890),
                ("72o", 0.000, 0.966_373),
                ("22", 0.000, 1.502_804),
                ("K9o", 0.000, 1.396_924),
                ("Q7s", 0.000, 1.310_878),
            ],
        ),
        (
            &[0],
            30.944,
            3.154_365,
            &[
                ("AA", 1.000, 3.696_433),
                ("KQs", 1.000, 3.244_603),
                ("A5o", 1.000, 3.167_577),
                ("T9s", 1.000, 3.190_022),
                ("72o", 0.000, 3.028_200),
                ("22", 1.000, 3.199_303),
                ("K9o", 0.000, 3.143_886),
                ("Q7s", 0.000, 3.150_262),
            ],
        ),
        (
            &[1, 2],
            10.106,
            2.709_393,
            &[
                ("AA", 1.000, 3.764_902),
                ("KQs", 1.000, 2.782_298),
                ("A5o", 0.000, 2.523_956),
                ("T9s", 0.000, 2.294_578),
                ("72o", 0.000, 1.488_447),
                ("22", 0.000, 2.198_661),
                ("K9o", 0.000, 2.507_546),
                ("Q7s", 0.000, 2.333_110),
            ],
        ),
        (
            &[1, 3],
            45.074,
            1.596_682,
            &[
                ("AA", 1.000, 2.762_942),
                ("KQs", 1.000, 2.040_320),
                ("A5o", 1.000, 1.848_741),
                ("T9s", 1.000, 1.681_491),
                ("72o", 0.000, 1.088_847),
                ("22", 1.000, 1.612_355),
                ("K9o", 1.000, 1.837_893),
                ("Q7s", 1.000, 1.709_138),
            ],
        ),
        (
            &[1],
            85.834,
            4.079_277,
            &[
                ("AA", 1.000, 4.709_226),
                ("KQs", 1.000, 4.359_142),
                ("A5o", 1.000, 4.269_817),
                ("T9s", 1.000, 4.203_553),
                ("72o", 0.000, 4.044_636),
                ("22", 1.000, 4.248_455),
                ("K9o", 1.000, 4.253_483),
                ("Q7s", 1.000, 4.186_332),
            ],
        ),
        (
            &[2, 3],
            58.069,
            1.546_227,
            &[
                ("AA", 1.000, 2.761_165),
                ("KQs", 1.000, 2.059_524),
                ("A5o", 1.000, 1.880_805),
                ("T9s", 1.000, 1.759_046),
                ("72o", 0.000, 1.137_065),
                ("22", 1.000, 1.635_892),
                ("K9o", 1.000, 1.880_736),
                ("Q7s", 1.000, 1.769_850),
            ],
        ),
        (
            &[2],
            100.000,
            2.589_904,
            &[
                ("AA", 1.000, 3.661_862),
                ("KQs", 1.000, 3.192_062),
                ("A5o", 1.000, 3.048_955),
                ("T9s", 1.000, 2.898_175),
                ("72o", 1.000, 2.598_640),
                ("22", 1.000, 2.962_949),
                ("K9o", 1.000, 3.038_605),
                ("Q7s", 1.000, 2.915_132),
            ],
        ),
    ];

    /// Decisions of the old solver at the spot `fgs_forced` of the HRC model.
    const FGS_FORCED: &[Expected] = &[
        (
            &[0, 1],
            100.000,
            4.693_294,
            &[
                ("AA", 1.000, 5.572_862),
                ("KQs", 1.000, 5.365_841),
                ("A5o", 1.000, 5.309_134),
                ("T9s", 1.000, 5.275_374),
                ("72o", 1.000, 5.088_891),
                ("22", 1.000, 5.243_248),
                ("K9o", 1.000, 5.311_906),
                ("Q7s", 1.000, 5.277_879),
            ],
        ),
        (
            &[0, 2],
            100.000,
            2.726_844,
            &[
                ("AA", 1.000, 3.878_832),
                ("KQs", 1.000, 3.493_593),
                ("A5o", 1.000, 3.387_751),
                ("T9s", 1.000, 3.325_101),
                ("72o", 1.000, 2.977_842),
                ("22", 1.000, 3.265_655),
                ("K9o", 1.000, 3.393_132),
                ("Q7s", 1.000, 3.329_707),
            ],
        ),
        (
            &[0, 3],
            100.000,
            2.991_765,
            &[
                ("AA", 1.000, 4.318_268),
                ("KQs", 1.000, 4.062_054),
                ("A5o", 1.000, 3.988_510),
                ("T9s", 1.000, 3.948_559),
                ("72o", 1.000, 3.715_253),
                ("22", 1.000, 3.912_360),
                ("K9o", 1.000, 3.994_302),
                ("Q7s", 1.000, 3.951_081),
            ],
        ),
        (
            &[0],
            100.000,
            0.028_628,
            &[
                ("AA", 1.000, 1.419_517),
                ("KQs", 1.000, 1.057_544),
                ("A5o", 1.000, 0.964_081),
                ("T9s", 1.000, 0.901_954),
                ("72o", 1.000, 0.580_135),
                ("22", 1.000, 0.839_757),
                ("K9o", 1.000, 0.964_932),
                ("Q7s", 1.000, 0.907_311),
            ],
        ),
        (
            &[1, 2],
            6.637,
            2.864_785,
            &[
                ("AA", 1.000, 3.469_502),
                ("KQs", 0.000, 2.848_168),
                ("A5o", 0.000, 2.696_113),
                ("T9s", 0.000, 2.584_909),
                ("72o", 0.000, 2.038_750),
                ("22", 0.000, 2.469_272),
                ("K9o", 0.000, 2.691_690),
                ("Q7s", 0.000, 2.595_543),
            ],
        ),
        (
            &[1, 3],
            4.223,
            3.262_837,
            &[
                ("AA", 1.000, 3.925_477),
                ("KQs", 0.000, 3.188_158),
                ("A5o", 0.000, 3.006_442),
                ("T9s", 0.000, 2.875_175),
                ("72o", 0.000, 2.226_111),
                ("22", 0.000, 2.739_304),
                ("K9o", 0.000, 3.002_091),
                ("Q7s", 0.000, 2.887_574),
            ],
        ),
        (
            &[1],
            100.000,
            4.511_750,
            &[
                ("AA", 1.000, 4.806_142),
                ("KQs", 1.000, 4.732_975),
                ("A5o", 1.000, 4.715_334),
                ("T9s", 1.000, 4.722_144),
                ("72o", 1.000, 4.691_124),
                ("22", 1.000, 4.709_564),
                ("K9o", 1.000, 4.718_207),
                ("Q7s", 1.000, 4.715_284),
            ],
        ),
        (
            &[2, 3],
            69.416,
            3.204_165,
            &[
                ("AA", 1.000, 4.463_455),
                ("KQs", 1.000, 3.440_459),
                ("A5o", 1.000, 3.235_857),
                ("T9s", 1.000, 3.361_271),
                ("72o", 0.000, 3.108_031),
                ("22", 1.000, 3.420_247),
                ("K9o", 1.000, 3.276_847),
                ("Q7s", 1.000, 3.286_601),
            ],
        ),
        (
            &[2],
            8.660,
            2.827_069,
            &[
                ("AA", 1.000, 3.253_592),
                ("KQs", 0.951, 2.828_591),
                ("A5o", 0.000, 2.715_843),
                ("T9s", 0.000, 2.617_327),
                ("72o", 0.000, 2.275_239),
                ("22", 0.000, 2.563_988),
                ("K9o", 0.000, 2.710_456),
                ("Q7s", 0.000, 2.609_367),
            ],
        ),
    ];
}
