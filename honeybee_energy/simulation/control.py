# coding=utf-8
"""Simulation controls for which types of calculations to run."""
from __future__ import division

from honeybee.typing import float_in_range_excl_incl, int_positive

from ..reader import parse_idf_string
from ..writer import generate_idf_string


class SimulationControl(object):
    """Simulation controls for which types of calculations to run.

    Args:
        do_zone_sizing: Boolean for whether the zone sizing calculation
            should be run. Default: True.
        do_system_sizing: Boolean for whether the system sizing calculation
            should be run. Default: True.
        do_plant_sizing: Boolean for whether the plant sizing calculation
            should be run. Default: True.
        run_for_sizing_periods: Boolean for whether the simulation should
            be run for the sizing periods. Default: False.
        run_for_run_periods: Boolean for whether the simulation should
            be run for the run periods. Default: True.
        loads_convergence_tolerance: An optional number greater than 0 and less
            than or equal to 0.5 for the fractional tolerance on zone loads that
            determines when the warmup period has converged. If None, the
            EnergyPlus default of 0.04 will be used. (Default: None).
        temperature_convergence_tolerance: An optional number greater than 0 and
            less than or equal to 0.5 for the tolerance on zone temperatures
            in delta C that determines when the warmup period has converged.
            If None, the EnergyPlus default of 0.4 will be used. (Default: None).
        maximum_warmup_days: An optional positive integer for the maximum number
            of warmup days that may be simulated before EnergyPlus gives up
            on convergence. If None, the EnergyPlus default of 25
            will be used. (Default: None).
        minimum_warmup_days: An optional positive integer for the minimum number
            of warmup days that are always simulated before checking convergence.
            If None, the EnergyPlus default of 1 will be used. (Default: None).

    Properties:
        * do_zone_sizing
        * do_system_sizing
        * do_plant_sizing
        * run_for_sizing_periods
        * run_for_run_periods
        * loads_convergence_tolerance
        * temperature_convergence_tolerance
        * maximum_warmup_days
        * minimum_warmup_days
    """
    __slots__ = ('_do_zone_sizing', '_do_system_sizing', '_do_plant_sizing',
                 '_run_for_sizing_periods', '_run_for_run_periods',
                 '_loads_convergence_tolerance', '_temperature_convergence_tolerance',
                 '_maximum_warmup_days', '_minimum_warmup_days')

    def __init__(self, do_zone_sizing=True, do_system_sizing=True,
                 do_plant_sizing=True, run_for_sizing_periods=False,
                 run_for_run_periods=True, loads_convergence_tolerance=None,
                 temperature_convergence_tolerance=None, maximum_warmup_days=None,
                 minimum_warmup_days=None):
        """Initialize SimulationControl."""
        self.do_zone_sizing = do_zone_sizing
        self.do_system_sizing = do_system_sizing
        self.do_plant_sizing = do_plant_sizing
        self.run_for_sizing_periods = run_for_sizing_periods
        self.run_for_run_periods = run_for_run_periods
        self.loads_convergence_tolerance = loads_convergence_tolerance
        self.temperature_convergence_tolerance = temperature_convergence_tolerance
        self._maximum_warmup_days = None  # set before checking minimum against it
        self._minimum_warmup_days = None
        self.maximum_warmup_days = maximum_warmup_days
        self.minimum_warmup_days = minimum_warmup_days

    @property
    def do_zone_sizing(self):
        """Get or set a boolean for whether the zone sizing calculation is run."""
        return self._do_zone_sizing

    @do_zone_sizing.setter
    def do_zone_sizing(self, value):
        self._do_zone_sizing = bool(value)

    @property
    def do_system_sizing(self):
        """Get or set a boolean for whether the system sizing calculation is run."""
        return self._do_system_sizing

    @do_system_sizing.setter
    def do_system_sizing(self, value):
        self._do_system_sizing = bool(value)

    @property
    def do_plant_sizing(self):
        """Get or set a boolean for whether the plant sizing calculation is run."""
        return self._do_plant_sizing

    @do_plant_sizing.setter
    def do_plant_sizing(self, value):
        self._do_plant_sizing = bool(value)

    @property
    def run_for_sizing_periods(self):
        """Get or set a boolean for whether the simulation is run for sizing periods."""
        return self._run_for_sizing_periods

    @run_for_sizing_periods.setter
    def run_for_sizing_periods(self, value):
        self._run_for_sizing_periods = bool(value)

    @property
    def run_for_run_periods(self):
        """Get or set a boolean for whether the simulation is run for run periods."""
        return self._run_for_run_periods

    @run_for_run_periods.setter
    def run_for_run_periods(self, value):
        self._run_for_run_periods = bool(value)

    @property
    def loads_convergence_tolerance(self):
        """Get or set an optional number for the warmup loads convergence tolerance.

        This is a fraction greater than 0 and less than or equal to 0.5.
        None means the EnergyPlus default (0.04) is used.
        """
        return self._loads_convergence_tolerance

    @loads_convergence_tolerance.setter
    def loads_convergence_tolerance(self, value):
        if value is not None:
            value = float_in_range_excl_incl(
                value, 0, 0.5, 'loads convergence tolerance')
        self._loads_convergence_tolerance = value

    @property
    def temperature_convergence_tolerance(self):
        """Get or set an optional number for the warmup temperature convergence tolerance.

        This is in delta C, greater than 0 and less than or equal to 0.5.
        None means the EnergyPlus default (0.4) is used.
        """
        return self._temperature_convergence_tolerance

    @temperature_convergence_tolerance.setter
    def temperature_convergence_tolerance(self, value):
        if value is not None:
            value = float_in_range_excl_incl(
                value, 0, 0.5, 'temperature convergence tolerance')
        self._temperature_convergence_tolerance = value

    @property
    def maximum_warmup_days(self):
        """Get or set an optional integer for the maximum number of warmup days.

        None means the EnergyPlus default (25) is used.
        """
        return self._maximum_warmup_days

    @maximum_warmup_days.setter
    def maximum_warmup_days(self, value):
        if value is not None:
            value = int_positive(value, 'maximum warmup days')
            assert value > 0, 'Maximum warmup days must be greater than 0.'
            if self._minimum_warmup_days is not None:
                assert value >= self._minimum_warmup_days, 'Maximum warmup days ' \
                    '({}) must be greater than or equal to minimum warmup days ' \
                    '({}).'.format(value, self._minimum_warmup_days)
        self._maximum_warmup_days = value

    @property
    def minimum_warmup_days(self):
        """Get or set an optional integer for the minimum number of warmup days.

        None means the EnergyPlus default (1) is used.
        """
        return self._minimum_warmup_days

    @minimum_warmup_days.setter
    def minimum_warmup_days(self, value):
        if value is not None:
            value = int_positive(value, 'minimum warmup days')
            assert value > 0, 'Minimum warmup days must be greater than 0.'
            if self._maximum_warmup_days is not None:
                assert value <= self._maximum_warmup_days, 'Minimum warmup days ' \
                    '({}) must be less than or equal to maximum warmup days ' \
                    '({}).'.format(value, self._maximum_warmup_days)
        self._minimum_warmup_days = value

    def building_fields(self):
        """Get the warmup convergence values for an EnergyPlus Building object.

        Returns:
            A tuple with four values for the Building object's loads convergence
            tolerance, temperature convergence tolerance, maximum number of warmup
            days and minimum number of warmup days. Unset values are empty strings
            so that EnergyPlus uses its defaults.
        """
        return tuple('' if v is None else v for v in (
            self.loads_convergence_tolerance, self.temperature_convergence_tolerance,
            self.maximum_warmup_days, self.minimum_warmup_days))

    @classmethod
    def from_idf(cls, idf_string):
        """Create a SimulationControl object from an EnergyPlus IDF text string.

        Args:
            idf_string: A text string fully describing an EnergyPlus
                SimulationControl definition.
        """
        # check the inputs
        ep_strs = parse_idf_string(idf_string, 'SimulationControl,')

        # extract the properties from the string
        do_zone_sizing = False
        do_system_sizing = False
        do_plant_sizing = False
        run_for_sizing_periods = True
        run_for_run_periods = True
        try:
            do_zone_sizing = True if ep_strs[0].lower() == 'yes' else False
            do_system_sizing = True if ep_strs[1].lower() == 'yes' else False
            do_plant_sizing = True if ep_strs[2].lower() == 'yes' else False
            run_for_sizing_periods = False if ep_strs[3].lower() == 'no' else True
            run_for_run_periods = False if ep_strs[4].lower() == 'no' else True
        except IndexError:
            pass  # shorter SimulationControl definition

        return cls(do_zone_sizing, do_system_sizing, do_plant_sizing,
                   run_for_sizing_periods, run_for_run_periods)

    @classmethod
    def from_dict(cls, data):
        """Create a SimulationControl object from a dictionary.

        Args:
            data: A SimulationControl dictionary in following the format below.

        .. code-block:: python

            {
            "type": "SimulationControl",
            "do_zone_sizing": True,
            "do_system_sizing": True,
            "do_plant_sizing": True,
            "run_for_sizing_periods": False,
            "run_for_run_periods": True,
            "loads_convergence_tolerance": 0.04,  # optional
            "temperature_convergence_tolerance": 0.4,  # optional
            "maximum_warmup_days": 25,  # optional
            "minimum_warmup_days": 1  # optional
            }
        """
        assert data['type'] == 'SimulationControl', \
            'Expected SimulationControl dictionary. Got {}.'.format(data['type'])
        do_zone_sizing = data['do_zone_sizing'] if \
            'do_zone_sizing' in data else True
        do_system_sizing = data['do_system_sizing'] if \
            'do_system_sizing' in data else True
        do_plant_sizing = data['do_plant_sizing'] if \
            'do_plant_sizing' in data else True
        run_for_sizing_periods = data['run_for_sizing_periods'] if \
            'run_for_sizing_periods' in data else False
        run_for_run_periods = data['run_for_run_periods'] if \
            'run_for_run_periods' in data else False
        return cls(do_zone_sizing, do_system_sizing, do_plant_sizing,
                   run_for_sizing_periods, run_for_run_periods,
                   data.get('loads_convergence_tolerance'),
                   data.get('temperature_convergence_tolerance'),
                   data.get('maximum_warmup_days'),
                   data.get('minimum_warmup_days'))

    def to_idf(self):
        """Get an EnergyPlus string representation of the SimulationControl.

        .. code-block:: shell 

            SimulationControl,
                Yes,                      !- do zone sizing
                Yes,                      !- do system sizing
                Yes,                      !- do plant sizing
                No,                       !- run for sizing periods
                Yes;                      !- run for run periods
        """
        do_zone_sizing = 'Yes' if self.do_zone_sizing else 'No'
        do_system_sizing = 'Yes' if self.do_system_sizing else 'No'
        do_plant_sizing = 'Yes' if self.do_plant_sizing else 'No'
        run_for_sizing_periods = 'Yes' if self.run_for_sizing_periods else 'No'
        run_for_run_periods = 'Yes' if self.run_for_run_periods else 'No'
        values = (do_zone_sizing, do_system_sizing, do_plant_sizing,
                  run_for_sizing_periods, run_for_run_periods)
        comments = ('do zone sizing', 'do system sizing', 'do plant sizing',
                    'run for sizing periods', 'run for run periods')
        return generate_idf_string('SimulationControl', values, comments)

    def to_dict(self):
        """SimulationControl dictionary representation."""
        base = {
            'type': 'SimulationControl',
            'do_zone_sizing': self.do_zone_sizing,
            'do_system_sizing': self.do_system_sizing,
            'do_plant_sizing': self.do_plant_sizing,
            'run_for_sizing_periods': self.run_for_sizing_periods,
            'run_for_run_periods': self.run_for_run_periods
        }
        if self.loads_convergence_tolerance is not None:
            base['loads_convergence_tolerance'] = self.loads_convergence_tolerance
        if self.temperature_convergence_tolerance is not None:
            base['temperature_convergence_tolerance'] = \
                self.temperature_convergence_tolerance
        if self.maximum_warmup_days is not None:
            base['maximum_warmup_days'] = self.maximum_warmup_days
        if self.minimum_warmup_days is not None:
            base['minimum_warmup_days'] = self.minimum_warmup_days
        return base

    def duplicate(self):
        """Get a copy of this object."""
        return self.__copy__()

    def ToString(self):
        """Overwrite .NET ToString."""
        return self.__repr__()

    def __copy__(self):
        return SimulationControl(
            self.do_zone_sizing, self.do_system_sizing,
            self.do_plant_sizing, self.run_for_sizing_periods,
            self.run_for_run_periods, self.loads_convergence_tolerance,
            self.temperature_convergence_tolerance, self.maximum_warmup_days,
            self.minimum_warmup_days)

    def __key(self):
        """A tuple based on the object properties, useful for hashing."""
        return (self.do_zone_sizing, self.do_system_sizing, self.do_plant_sizing,
                self.run_for_sizing_periods, self.run_for_run_periods,
                self.loads_convergence_tolerance,
                self.temperature_convergence_tolerance,
                self.maximum_warmup_days, self.minimum_warmup_days)

    def __hash__(self):
        return hash(self.__key())

    def __eq__(self, other):
        return isinstance(other, SimulationControl) and self.__key() == other.__key()

    def __ne__(self, other):
        return not self.__eq__(other)

    def __repr__(self):
        return self.to_idf()
