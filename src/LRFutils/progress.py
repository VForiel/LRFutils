from . import color
from time import time
import datetime
from typing import Union

class Bar():
    """Progress bar drawn on one terminal line.

    Call the bar with the current progress to redraw it: it shows the percentage, ``progress/max``, the elapsed time
    and the estimated time of arrival (ETA), averaged over the last ``average_ETA`` updates. It turns green and ends the
    line when ``progress`` reaches ``max``, or yellow when it is stopped early.

    Parameters
    ----------
    max : float or int
        Value of the progress at the end.
    width : int
        Width of the whole line, in characters.
    prefix : str
        Text shown before the bar.
    eta : bool
        Show the estimated time of arrival.
    decimals : int
        Decimals of the percentage.
    show_duration : bool
        Show the elapsed time.
    average_ETA : int
        Number of updates the ETA is averaged on.

    Examples
    --------
    >>> from LRFutils import progress
    >>> bar = progress.Bar(max=200, prefix="Simulation")
    >>> for i in range(201):
    ...     bar(i)
    Simulation ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 100% 200/200 0:00:03
    """



    # ________________________________________________________________________________
    # Create a progress bar

    def __init__(self, max:Union[float,int] = 1, width:int = 80, prefix:str = "", eta:bool = True,  decimals:int = 0, show_duration:bool = True, average_ETA:int = 10):
        self.max = max
        self.width = width if isinstance(width,int) else 80
        self.prefix = prefix
        self.eta = eta
        self.decimals = decimals
        self._last_progress = 0
        self.previous_progress = [0]
        self.previous_update = []
        self.lastETA = "-"
        self.start_at = time()
        self.duration = show_duration
        self.average_ETA = average_ETA


    # ________________________________________________________________________________
    # Compute the ETA

    def update_eta(self, progress):
        """Return the estimated time of arrival for ``progress`` (``"-"`` while unknown); used by :meth:`__call__`.
        """

        # Get index of the i-th revious update to average the ETA on i updates
        if len(self.previous_progress) <= self.average_ETA:
            i = 0
        else:
            i = -self.average_ETA

         # Compute progression since the i-th previous update
        progression = progress - self.previous_progress[i]
        todo = self.max - progress

        # If there is no progression or the bar was just created, it update the data but return the same ETA
        if progression == 0 or self.previous_update == []:
            self.previous_update.append(time())
            self.previous_progress.append(progress)
            self.lastETA = "-"
            return self.lastETA

        # If the bar was updated less than one second before,
        # we don't update it again to not slow the program
        if time()-self.previous_update[-1] < 1:
            return self.lastETA

        # Compute the ETA in seconds
        seconds = todo / progression * (time() - self.previous_update[i])

        # Update bar data
        self.previous_update.append(time())
        self.previous_progress.append(progress)

        # If the ETA is negative, then we show an undefined ETA
        if seconds < 0:
            self.lastETA = "-"
        # Else we return the number of seconds
        else:
            self.lastETA = str(datetime.timedelta(seconds=seconds)).split(".")[0]
        
        return self.lastETA

    

    # ________________________________________________________________________________
    # Update the progress bar

    def __call__(self, progress: float, prefix=None, stop=False):
        """Redraw the bar for ``progress``.

        Parameters
        ----------
        progress : float
            Current progress, between 0 and ``max``.
        prefix : str, optional
            Replaces the prefix for this update (for instance the name of the current step).
        stop : bool
            End the bar on this update (new line, yellow if not complete).

        Examples
        --------
        >>> bar = progress.Bar(max=3)
        >>> for step in ["load", "fit", "save"]:
        ...     bar(["load", "fit", "save"].index(step) + 1, prefix=step)
        """
        if prefix is None: prefix = self.prefix
        else: prefix = str(prefix)

        # stop() needs the latest value even when ETA sampling is disabled or throttled.
        self._last_progress = progress
        progress_normed = progress / self.max
        if progress == self.max : stop = True
        color_bar = color.fg.yellow if stop and progress_normed != 1 else color.fg.lightgreen 

        if stop: end = "\n"
        else:    end = "\r"

        if type(progress) == float: progress = round(progress, self.decimals)
        percent  = f" {color_bar}{round(progress_normed*100,self.decimals)                                        if self.decimals > 0 else int(progress_normed*100)}%"
        frac     = f" {color.fg.lightred}{progress}/{self.max}"                                                  if self.max is not None else ''
        eta      = f" {color.stop}eta {color.fg.blue}{self.update_eta(progress)}"                                  if self.eta and not stop else ''
        duration = f" {color.fg.purple}{str(datetime.timedelta(seconds=time() - self.start_at)).split('.')[0]}"  if self.duration else ''

        prefix  = '' if prefix == '' else color.stop + prefix + ' '
        suffix  = f"{percent}{frac}{duration}{eta}"

        barwidth = self.width - len(color.clear(suffix)) - len(color.clear(prefix))
        barwidth = max(barwidth,10)

        currentBar = int(round(min(progress_normed*barwidth,barwidth)))
        minBar     = int(min(progress_normed*barwidth,barwidth))

        if progress_normed == 0:   bar = color.fg.lightgrey      + '━' * barwidth
        elif progress_normed == 1: bar = color.fg.lightgreen + '━' * barwidth
        elif currentBar == minBar: bar = color_bar + '━' * currentBar       + color.fg.lightgrey      + '╺' + color.fg.lightgrey  + '━' * (barwidth - currentBar - 1)
        else:                      bar = color_bar + '━' * (currentBar - 1) + color_bar + '╸' + color.fg.lightgrey  + '━' * (barwidth - currentBar)

        msg = f"{prefix}{bar}{suffix}{color.stop}"
        print(msg, end=end)



    # ________________________________________________________________________________
    # Stop the progress bar

    def stop(self):
        """End the bar at its last progress (in yellow if not complete) and reset it.

        Examples
        --------
        >>> bar = progress.Bar(max=100)
        >>> for i in range(100):
        ...     if converged(i):
        ...         bar.stop()
        ...         break
        ...     bar(i)
        """
        self(self._last_progress, stop=True)
        self._last_progress = 0
        self.previous_progress = [0]
        self.lastUpdate = None