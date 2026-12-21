import unittest
from decimal import Decimal

from aqi.algos.epa import EPA_2012 as AQI
from aqi.algos.epa import EPA_2015, EPA_2024
from aqi.constants import (
    POLLUTANT_CO_8H,
    POLLUTANT_O3_1H,
    POLLUTANT_O3_8H,
    POLLUTANT_PM25,
)


class TestEPA(unittest.TestCase):
    """
    Test the EPA algorithm based on examples from the EPA official doc, the
    ones of the 2013 edition: this is EPA_2012, see test_epa_versions for the
    later versions.
    """

    def test_PM25(self):
        """Test PM2.5 AQI"""
        myaqi = AQI()
        self.assertEqual(myaqi.iaqi(POLLUTANT_PM25, "9.3"), 39)
        self.assertEqual(myaqi.iaqi(POLLUTANT_PM25, "15"), 57)
        self.assertEqual(myaqi.iaqi(POLLUTANT_PM25, "49.5"), 135)
        self.assertEqual(myaqi.iaqi(POLLUTANT_PM25, "235.4"), 285)

    def test_O3(self):
        """Test Ozone AQI"""
        myaqi = AQI()
        self.assertEqual(myaqi.iaqi(POLLUTANT_O3_8H, "0.08753333"), 129)
        self.assertEqual(myaqi.iaqi(POLLUTANT_O3_1H, "0.162"), 147)
        self.assertEqual(myaqi.iaqi(POLLUTANT_O3_8H, "0.141"), 211)

    def test_O3_PM25_CO(self):
        """Test O3, PM2.5 and CO AQI"""
        myaqi = AQI()
        self.assertEqual(myaqi.iaqi(POLLUTANT_O3_8H, "0.077"), 104)
        self.assertEqual(myaqi.iaqi(POLLUTANT_PM25, "35.9"), 102)
        self.assertEqual(myaqi.iaqi(POLLUTANT_CO_8H, "8.4"), 90)
        self.assertEqual(
            myaqi.aqi(
                [
                    (POLLUTANT_O3_8H, "0.077"),
                    (POLLUTANT_PM25, "35.9"),
                    (POLLUTANT_CO_8H, "8.4"),
                ]
            ),
            104,
        )

    def test_to_cc(self):
        """Test conversion to concentration"""
        myaqi = AQI()
        self.assertEqual(myaqi.cc(POLLUTANT_PM25, "39"), Decimal("9.3"))
        self.assertEqual(myaqi.cc(POLLUTANT_PM25, "50"), Decimal("12"))
        self.assertEqual(myaqi.cc(POLLUTANT_PM25, "100"), Decimal("35.4"))
        self.assertEqual(myaqi.cc(POLLUTANT_PM25, "345"), Decimal("294.9"))

    def test_blank_bp(self):
        """Test blank breakpoints"""
        myaqi = AQI()
        self.assertEqual(myaqi.iaqi(POLLUTANT_O3_8H, "0.087"), 129)

    def test_exact_interpolation(self):
        """The interpolation is exact before rounding: CO 3.3 ppm is
        50 / 4.4 * 3.3 = 37.5, a tie, which a Decimal slope made 37.4999..."""
        for version in (AQI, EPA_2015, EPA_2024):
            myaqi = version()
            self.assertEqual(myaqi.iaqi(POLLUTANT_CO_8H, "3.3"), 38)
