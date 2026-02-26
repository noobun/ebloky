import requests
import json
from typing import Union
from pathlib import Path
import logging
import sys
from datetime import date
from datetime import datetime
from re import Pattern

# Add a custom TRACE level (below DEBUG) for very verbose diagnostics.
TRACE_LEVEL_NUM = 9
logging.addLevelName(TRACE_LEVEL_NUM, "TRACE")


def _logger_trace(self, message, *args, **kws) -> None:
    """Log a message at TRACE level.

    Args:
        self (logging.Logger): Logger instance.
        message (str): Message to log.
        args: Format arguments (tuple).
        kws: Additional keyword arguments (dict).
    """
    # Instance method for Logger.trace(); respects logger's enabled level
    if self.isEnabledFor(TRACE_LEVEL_NUM):
        self._log(TRACE_LEVEL_NUM, message, args, **kws)


if not hasattr(logging.Logger, "trace"):
    # Attach the trace level method to the standard Logger class
    logging.Logger.trace = _logger_trace  # type: ignore


def trace(msg, *args, **kws) -> None:
    """Log a message at TRACE level (module-level convenience function).

    Args:
        msg (str): Message to log.
        args: Format arguments (tuple).
        kws: Additional keyword arguments (dict).
    """
    # Convenience module-level function mirroring other logging methods
    logging.log(TRACE_LEVEL_NUM, msg, *args, **kws)


logging.trace = trace  # type: ignore


class Logger(logging.Logger):
    """Custom logger with support for TRACE level and dual output streams.

    Logs to both a file (ebloky.log) and console with configurable verbosity.
    """

    def __init__(self, name, level=0, verbose=0) -> None:
        """Initialize the Logger with specified verbosity level.

        Args:
            name (str): Logger name.
            level (int): Base logging level (default: 0).
            verbose (int): Verbosity count where 0=INFO, 1=DEBUG, 2+=TRACE (default: 0).
        """
        super().__init__(name, level)
        # configure logging on this logger instance
        logger = self
        logger.name = name
        logger.setLevel(TRACE_LEVEL_NUM)

        # File handler always records detailed logs to `ebloky.log` so users
        # can inspect trace/debug information after a run.
        file_handler = logging.FileHandler("ebloky.log", encoding="utf-8")
        # file captures TRACE when at least one -v, otherwise DEBUG
        file_handler.setLevel(TRACE_LEVEL_NUM if verbose >= 1 else logging.DEBUG)
        # pad levelname to 8 chars so columns align regardless of level
        file_handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)-8s %(message)s")
        )

        # Console handler prints concise messages to stdout. Verbosity on
        # console is controlled by the `-v` count: none => INFO, -v => DEBUG,
        # -vv+ => TRACE for live debugging.
        console_handler = logging.StreamHandler(sys.stdout)
        if verbose >= 2:
            console_level = TRACE_LEVEL_NUM
        elif verbose == 1:
            console_level = logging.DEBUG
        else:
            console_level = logging.INFO
        console_handler.setLevel(console_level)
        console_handler.setFormatter(logging.Formatter("%(levelname)-8s: %(message)s"))

        # prevent adding duplicate handlers if main called multiple times
        if not logger.handlers:
            logger.addHandler(file_handler)
            logger.addHandler(console_handler)

        # record initialization details at debug level
        logger.debug("Logger initialized with verbosity %d", verbose)


logger = Logger(__name__, verbose=0)


class RequestManager:
    """Manage construction and execution of HTTP requests to e-bloc AJAX endpoints.

    The RequestManager centralizes headers, cookie construction and a
    small service matrix mapping friendly service keys to URL, payload
    defaults and output types.
    """

    def __init__(self, cap: int = 999):
        """Create a RequestManager with default headers, cookie template and state.

        The instance exposes `forgeRequest` to build a request descriptor
        and `executeRequest` to perform the HTTP call.

        Args:
            cap (int): Maximum number of requests allowed for this manager
                before further calls are rejected. This is a local, in-memory
                safeguard to prevent accidental flooding of the remote API.
        """
        self.PHPSESSID: str | None = None
        self.username: str | None = None
        self.ASID: int | None = None
        self.APID: int | None = None
        self.UserAgent = "Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36"
        self.ContentType = "application/x-www-form-urlencoded"
        self.cookie = {
            "PHPSESSID": self.PHPSESSID,
            "avizier-luna-cur": "-",
            "facturi-luna-cur": "-",
            "index-luna-cur": "-",
            "asoc-cur": self.ASID,
            "home-ap-cur": f"{self.ASID}_{self.APID}",
            "home-stat-cur": None,
            "username": self.username,
        }
        self.logger = logging.getLogger(__name__)
        self.allowreq = cap

    def getRemainingRequest(self) -> int:
        """Return the number of remaining requests allowed for this manager.

        Returns:
            int: Remaining request allowance (decrements on each successful
                 call to `executeRequest`).
        """

        return self.allowreq

    def forgeRequest(self, service: str, sessiondata: dict, custom: dict = {}) -> dict:
        """Return a request descriptor for a given service key.

        Args:
            service (str): One of the known service keys (e.g. "AjaxGetHomeAp").
            sessiondata (dict): Session dictionary used to populate cookies and headers.
            custom (dict): Service-specific overrides (payload params, months, ids).

        Returns:
            dict: A request descriptor containing keys like `method`, `url`, `header`,
                  `payload`, `params` and `output`.
        """

        genHeader = {
            "Cookie": self.loadCookie(sessiondata),
            "User-Agent": sessiondata.get("User-Agent", self.UserAgent),
            "Content-Type": sessiondata.get("Content-Type", self.ContentType),
        }

        matrix_base = {
            "method": "POST",
            "header": genHeader,
            "params": {},
            "payload": {},
            "output": str,
        }
        matrix_custom: dict = {
            "AjaxGetHomeAp": {
                "url": "https://www.e-bloc.ro/ajax/AjaxGetHomeAp.php",
                "payload": {"pIdAsoc": sessiondata.get("ASID", self.ASID), "pTip": 1},
            },
            "AjaxGetHomeApInfo": {
                "url": "https://www.e-bloc.ro/ajax/AjaxGetHomeApInfo.php",
                "payload": {
                    "pIdAsoc": sessiondata.get("ASID", self.ASID),
                    "pIdAp": sessiondata.get("APID", self.APID),
                },
            },
            "AjaxGetHomeStat": {
                "url": "https://www.e-bloc.ro/ajax/AjaxGetHomeStat.php",
                "payload": {
                    "pIdAsoc": sessiondata.get("ASID", self.ASID),
                    "pIdAp": sessiondata.get("APID", self.APID),
                    "pLuni": custom.get("months", 6),
                },
            },
            "AjaxGetPereteSubjects": {
                "url": "https://www.e-bloc.ro/ajax/AjaxGetPereteSubjects.php",
                "payload": {
                    "pIdAsoc": sessiondata.get("ASID", self.ASID),
                    "pLastSubjectTime": 0,
                    "pSubjects": custom.get("len", 6),
                },
            },
            "AjaxGetPereteRaspunsuri": {
                "url": "https://www.e-bloc.ro/ajax/AjaxGetPereteRaspunsuri.php",
                "payload": {
                    "pIdAsoc": sessiondata.get("ASID", self.ASID),
                    "pSubjectId": custom.get("comid", 0),
                    "pSubjects": custom.get("len", 6),
                },
            },
            "AjaxGetAvizierDoc": {
                "url": "https://www.e-bloc.ro/ajax/AjaxGetAvizierDoc.php",
                "payload": {
                    "pIdAsoc": sessiondata.get("ASID", self.ASID),
                    "pLuna": custom.get("ymonth", "2025-10"),
                    "pIdAp": sessiondata.get("APID", self.ASID),
                },
            },
            "AjaxGetAvizierLuni": {
                "url": "https://www.e-bloc.ro/ajax/AjaxGetAvizierLuni.php",
                "payload": {"pIdAsoc": sessiondata.get("ASID", self.ASID)},
            },
            "AjaxGetAccesBlocScara": {
                "url": "https://www.e-bloc.ro/ajax/AjaxGetAccesBlocScara.php",
                "payload": {
                    "pIdAsoc": sessiondata.get("ASID", self.ASID),
                    "pLuna": custom.get("ymonth", "2025-10"),
                    "pIdAp": sessiondata.get("APID", self.ASID),
                },
            },
            "AjaxGetIndexLuni": {
                "url": "https://www.e-bloc.ro/ajax/AjaxGetIndexLuni.php",
                "payload": {"pIdAsoc": sessiondata.get("ASID", self.ASID)},
            },
            "AjaxGetIndexContoare": {
                "url": "https://www.e-bloc.ro/ajax/AjaxGetIndexContoare.php",
                "payload": {
                    "pIdAsoc": sessiondata.get("ASID", self.ASID),
                    "pLuna": custom.get("ymonth", "2025-10"),
                    "pIdAp": sessiondata.get("APID", self.ASID),
                },
            },
            "AjaxGetPlatiAp": {
                "url": "https://www.e-bloc.ro/ajax/AjaxGetPlatiAp.php",
                "payload": {
                    "pIdAsoc": sessiondata.get("ASID", self.ASID),
                    "pIdAp": sessiondata.get("APID", self.ASID),
                },
            },
            "AjaxGetPlatiChitanteToti": {
                "url": "https://www.e-bloc.ro/ajax/AjaxGetPlatiChitanteToti.php",
                "payload": {
                    "pIdAsoc": sessiondata.get("ASID", self.ASID),
                    "pIdAp": sessiondata.get("APID", self.ASID),
                },
            },
            "AjaxGetPlatiDatoriiToti": {
                "url": "https://www.e-bloc.ro/ajax/AjaxGetPlatiDatoriiToti.php",
                "payload": {
                    "pIdAsoc": sessiondata.get("ASID", self.ASID),
                    "pIdAp": sessiondata.get("APID", self.ASID),
                },
            },
            "AjaxGetPlatiDatorii": {
                "url": "https://www.e-bloc.ro/ajax/AjaxGetPlatiDatorii.php",
                "payload": {
                    "pIdAsoc": sessiondata.get("ASID", self.ASID),
                    "pIdAp": sessiondata.get("APID", self.ASID),
                },
            },
            "AjaxGetPlatiChitante": {
                "url": "https://www.e-bloc.ro/ajax/AjaxGetPlatiChitante.php",
                "payload": {
                    "pIdAsoc": sessiondata.get("ASID", self.ASID),
                    "pIdAp": sessiondata.get("APID", self.ASID),
                },
            },
            "DownloadAvizierDoc": {
                "url": "https://www.e-bloc.ro/ajax/DownloadAvizierDoc.php",
                "params": {
                    "id": custom.get("docid", "2025-10"),
                },
                "method": "GET",
                "output": bytes,
            },
        }

        req = {**matrix_base}
        for key, value in matrix_custom.get(service, {}).items():
            req[key] = value

        return req

    def loadCookie(self, cookie: dict) -> str:
        """Merge provided session values into the cookie template and return a Cookie header string.

        Args:
            cookie (dict): Session values (may include `PHPSESSID`, `ASID`, `APID`, `username`).

        Returns:
            str: A semicolon-separated cookie header value.
        """

        for key, value in self.cookie.items():
            if key in cookie.keys():
                self.cookie[key] = cookie.get(key, None)

        return self.forgeCookie()

    def forgeCookie(self) -> str:
        """Build the cookie header string from the internal cookie template.

        Returns:
            str: Semicolon-delimited cookie string (e.g. "PHPSESSID=...;username=...").
        """

        cookie = []
        for key, value in self.cookie.items():
            cookie.append(f"{key}={value}")

        return ";".join(cookie)

    def executeRequest(self, req: dict) -> tuple:
        """Execute a forged request descriptor and return status and parsed data.

        Args:
            req (dict): Request descriptor produced by `forgeRequest`.

        Returns:
            tuple: `(status_code, data)` where `data` is the parsed JSON or
                   raw text/bytes depending on the declared `output`.
        """

        if self.allowreq == 0:
            logger.error("Maximum requests reached, any other req fill be drop")
            return (None, None)

        AJAX_URL: str | None = req.get("url", None)
        if AJAX_URL is None:
            return (None, None)

        headers = req.get("header", None)
        payload = req.get("payload", None)
        params = req.get("params", None)
        outtype = req.get("output", str)

        logger.debug(f"send {req.get('method', None)} request to {AJAX_URL}...")
        logger.debug(f"request defined by {req}")

        if req.get("method", None) == "POST":
            response = requests.post(
                AJAX_URL, headers=headers, data=payload, timeout=30, params=params
            )
        if req.get("method", None) == "GET":
            response = requests.get(
                AJAX_URL, headers=headers, data=payload, timeout=30, params=params
            )

        self.allowreq -= 1

        data = None
        if response.status_code == 200:
            # Attempt JSON decoding; fall back to text/bytes on failure
            try:
                data = response.json()
            except json.JSONDecodeError:
                logger.warning(
                    f"resp from {AJAX_URL} is not in json format, fallback to {outtype}"
                )
                if outtype is bytes:
                    data = response.content
                else:
                    data = response.text
        else:
            logger.error(f"https error: {response.status_code}")

        return (response.status_code, data)


class Ebloky:
    """Public wrapper exposing e-bloc convenience methods.

    `Ebloky` provides higher-level methods that use `RequestManager` to
    interact with e-bloc's AJAX endpoints. Methods return parsed data and
    are intentionally small to make testing and mocking straightforward.
    """

    def __init__(self, requestcap: int = 999, verbose: int = 0):
        """Create an `Ebloky` instance.

        This class is a thin, higher-level wrapper around :class:`RequestManager`.
        It holds a small `session` dictionary used to populate cookies and
        headers for outgoing requests and exposes convenience methods that map
        to the e-bloc AJAX endpoints.

        Args:
            requestcap (int): Maximum number of requests allowed by the
                underlying :class:`RequestManager`. Use this to limit the
                number of outbound requests performed during a run (useful for
                tests or conservative usage). Default is 999.
            verbose (int): Reserved verbosity level for per-instance logging.
                The parameter is currently reserved and not applied by the
                instance; configure the module-level logger (see :class:`Logger`)
                to control runtime verbosity and the custom TRACE level.
        """
        self.logger = logging.getLogger(__name__)
        self.rm = RequestManager(cap=requestcap)
        self.session: dict = {}

    def getRemainingRequests(self) -> int:
        """Return remaining request allowance from the internal manager.

        Returns:
            int: Number of requests that can still be made before the
                 manager blocks further requests.
        """

        return self.rm.getRemainingRequest()

    def getAvaiableAp(self, asid: int | None = None) -> dict:
        """Return a mapping of available apartment IDs to their display titles.

        If `asid` is provided the internal session `ASID` is updated so
        subsequent calls use the supplied association id.

        Args:
            asid (int|None): Optional association id to scope the query.

        Returns:
            dict: Mapping of `id_ap` -> `titlu` for available apartments.
        """
        if asid is None:
            asid = self.session.get("ASID", None)
        else:
            self.session["ASID"] = asid

        rawdata = self.__getLocationData()
        payload = {}
        if type(rawdata) is list:
            for ap in rawdata:
                payload[ap.get("id_ap", None)] = ap.get("titlu", None)

        return payload

    def printApNames(self, asid: int | None = None) -> None:
        """Print the human-readable names of available apartments to stdout.

        If `asid` is provided the internal session `ASID` is updated before
        fetching apartment names.

        Args:
            asid (int|None): Optional association id to scope the query.

        Returns:
            None
        """
        if asid is None:
            asid = self.session.get("ASID", None)
        else:
            self.session["ASID"] = asid

        rawdata = self.getAvaiableAp(asid)
        print("\n".join(rawdata.values()))

    def setAsID(self, asid: int) -> bool:
        """Set the session `ASID` value and update the internal cookie template.

        Args:
            asid (int): Association id to set in the session.

        Returns:
            bool: Always returns True after setting the value.
        """

        self.session["ASID"] = asid
        self.rm.loadCookie(self.session)
        return True

    def setApID(self, apid: int) -> bool:
        """Set the session `APID` value and update the internal cookie template.

        Args:
            apid (int): Apartment id to set in the session.

        Returns:
            bool: Always returns True after setting the value.
        """

        self.session["APID"] = apid
        self.rm.loadCookie(self.session)
        return True

    def loadssession(self, cookie: dict) -> Union[None, bool]:
        """Load an active session from a dictionary.

        The session dict should include keys such as `PHPSESSID`, `ASID`, `APID`
        and optionally `username`. This method updates the internal
        `RequestManager` cookie template and stores the session for subsequent
        requests.

        Args:
            cookie (dict): Session values.

        Returns:
            bool: True on success.
        """

        self.session = cookie
        self.rm.loadCookie(cookie)
        return True

    def loadsession(self, path: Path) -> Union[None, bool]:
        """Load a session from a JSON file.

        Args:
            path (Path): Path to a JSON file containing a session dict.

        Returns:
            bool: True on success, or None if the file does not exist.
        """

        if not path.exists():
            self.logger.error(f"{path.absolute} does not exists, session not loaded")
            return None

        session = json.loads(path.read_text())
        return self.loadssession(session)

    # Discutions
    def __getSubjects(self, cap: int) -> dict:
        """Return discussion subjects.

        Args:
            cap (int): Maximum number of subjects to return.

        Returns:
            dict: Parsed response from `AjaxGetPereteSubjects`.
        """

        # AjaxGetPereteSubjects
        req = self.rm.forgeRequest("AjaxGetPereteSubjects", self.session, {"len": cap})
        _, response = self.rm.executeRequest(req)
        return response

    def __getChatReplays(self, chatid: int, cap: int) -> dict:
        """Return replies for a given discussion subject.

        Args:
            chatid (int): Subject id.
            cap (int): Max number of replies to return.

        Returns:
            dict: Parsed JSON structure with replies.
        """

        # AjaxGetPereteRaspunsuri
        req = self.rm.forgeRequest(
            "AjaxGetPereteRaspunsuri", self.session, {"comid": chatid, "len": cap}
        )
        _, response = self.rm.executeRequest(req)
        return response

    def getDiscutions(self, cap: int = 999) -> dict:
        """Fetch subjects and their replies.

        This method aggregates `__getSubjects` and `__getChatReplays` and returns
        a mapping where each subject includes a `replays` key with replies.

        Args:
            cap (int): Maximum subjects/replies to fetch.

        Returns:
            dict: Aggregated subjects with replies.
        """

        subjects = self.__getSubjects(cap=cap)
        payload = {**subjects}
        for key, value in subjects.items():
            replays = self.__getChatReplays(chatid=int(value.get("id", 0)), cap=cap)
            payload[key]["replays"] = replays

        return payload

    # Documents
    def __getDocumentsForMonth(self, year: int, month: int) -> dict:
        """Retrieve documents for a specific year/month.

        Args:
            year (int): Year (e.g. 2025).
            month (int): Month (1-12).

        Returns:
            dict: Parsed response from `AjaxGetAvizierDoc`.
        """

        req = self.rm.forgeRequest(
            "AjaxGetAvizierDoc",
            self.session,
            {"ymonth": date(year, month, 1).strftime("%Y-%m")},
        )
        _, response = self.rm.executeRequest(req)
        return response

    def __getMonthsWithDocuments(self) -> list:
        """Return available months that contain documents.

        Returns:
            list: List of months (as returned by the endpoint).
        """

        req = self.rm.forgeRequest("AjaxGetAvizierLuni", self.session, {})
        _, response = self.rm.executeRequest(req)
        return response

    def documentsAvailableFor(
        self,
        year: int,
        month: int,
        pattern: Pattern | None = None,
    ) -> bool:
        """Return True if documents exist for the given year/month.

        When *pattern* is omitted the method simply checks the month list
        returned by ``AjaxGetAvizierLuni`` (existing behaviour).  If a compiled
        regular expression is provided, the method will fetch the documents for
        the specified month and return True only if at least one document title
        matches the pattern.  This enables callers to quickly verify the
        presence of particular kinds of files without downloading them.

        Args:
            year (int): Year.
            month (int): Month.
            pattern (Pattern | None): Optional compiled ``re`` pattern to test
                document ``titlu`` fields. If provided the month is considered
                available only when a matching document exists.

        Returns:
            bool: True if documents are available (and if *pattern* given,
                at least one document matches it).
        """

        docs = self.__getDocumentsForMonth(year=year, month=month)
        if pattern:
            for d in docs.values():
                if pattern.search(d.get("titlu", "")):
                    return True
        else:
            if docs:
                return True
        return False

    def __downloadDocument(self, docid: int, path: Path) -> bool:
        """Download a document by its id and write it to `path`.

        Args:
            docid (int): Document id as expected by the download endpoint.
            path (Path): File system path where the file will be written.

        Returns:
            bool: True on success.
        """

        req = self.rm.forgeRequest("DownloadAvizierDoc", self.session, {"docid": docid})
        _, response = self.rm.executeRequest(req)
        path.write_bytes(response)

        return True

    def getDocsInRange(
        self, pattern: Pattern, start: date, end: date, out_dir: Path
    ) -> tuple[bool, int, list]:
        """Download documents matching a filename regex pattern within a date range.

        This method retrieves all documents between the specified start and end dates
        (inclusive), filters them based on the provided compiled regex pattern, and
        downloads matching documents to the specified output directory.

        The function uses the document title field ('titlu') for pattern matching and
        automatically constructs the filename using the document ID and extension.

        Args:
            pattern (Pattern): Compiled regex pattern object (use `re.compile()`) to match
                document titles. For example: `re.compile(r'.*invoice.*')` or
                `re.compile(r'Lista de plată.*')`.
            start (date): Start date (inclusive). Must be a `datetime.date` object.
            end (date): End date (inclusive). Must be a `datetime.date` object.
            out_dir (Path): Directory where downloaded documents will be saved.
                Created automatically if it doesn't exist.

        Returns:
            tuple[bool, int, list]:
                bool: True if at least one document was downloaded.
                int: Number of downloaded documents.
                list: List of file paths written to `out_dir`.

        Raises:
            OSError: If the output directory cannot be created.

        Example:
            >>> from pathlib import Path
            >>> from datetime import date
            >>> import re
            >>> eb = Ebloky()
            >>> eb.loadsession(Path("./session.json"))
            >>> pattern = re.compile(r".*invoice.*")
            >>> success, _ = eb.getDocsInRange(
            ...     pattern=pattern,
            ...     start=date(2025, 9, 1),
            ...     end=date(2025, 10, 31),
            ...     out_dir=Path("./documents")
            ... )
            >>> if success:
            ...     print("Documents downloaded successfully")
        """
        try:
            out_dir.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            self.logger.error(f"Failed to create output directory {out_dir}: {e}")
            return (False, 0, [])

        if not out_dir.is_dir():
            self.logger.error(f"Output path is not a folder: {out_dir}")
            return (False, 0, [])

        available_dates: list[dict] = self.__getMonthsWithDocuments()
        nr = 0
        outs = []
        for entry in available_dates:
            st = datetime.strptime(entry.get("luna", "9999-12"), "%Y-%m").date()
            if start <= st <= end:
                docs: dict = self.__getDocumentsForMonth(st.year, st.month)
                for doc in docs.values():
                    if not pattern.search(doc.get("titlu", "")):
                        continue

                    logger.debug(f"Attempt to download {doc.get('titlu')}")
                    out_path = Path(f"{out_dir}/{doc.get('id')}.{doc.get('ext')}")
                    if self.__downloadDocument(
                        doc.get("id"),
                        out_path,
                    ):
                        nr += 1
                        outs.append(out_path)

        return (True if nr > 0 else False, nr, outs)

    def getDocumentIdsInRange(
        self,
        start: date,
        end: date,
        pattern: Pattern | None = None,
    ) -> list[int]:
        """Return document IDs within a date range, optionally matching a regex.

        This helper mirrors ``getDocsInRange`` but does **not** download files.
        It scans all available documents whose month falls between *start* and
        *end* (inclusive) and returns a list of their numeric IDs.
        The latter behavior is convenient when you only expect a specific document
        and want to avoid unpacking a singleton list.

        Args:
            start (date): Start date (inclusive).
            end (date): End date (inclusive).
            pattern (Pattern | None): Optional compiled regex.  Only documents with
                titles matching the pattern will be considered.

        Returns:
            list[int]: If *pattern* is None or multiple documents match the
                criteria, a list of IDs is returned.  If *pattern* is provided
                and exactly one document matches, that document's ID is returned
                directly.  An empty list is returned when no documents satisfy
                the criteria.

        Example:
            >>> from datetime import date
            >>> import re
            >>> eb = Ebloky()
            >>> eb.loadsession(Path("./session.json"))
            >>> ids = eb.getDocumentIdsInRange(
            ...     start=date(2025, 10, 1),
            ...     end=date(2025, 10, 31),
            ... )
            >>> print(ids)
            [39197069, 39197070]

            # filter by title content
            >>> ids = eb.getDocumentIdsInRange(
            ...     start=date(2025, 10, 1),
            ...     end=date(2025, 10, 31),
            ...     pattern=re.compile(r"invoice"),
            ... )
        """

        ids: list[int] = []
        available_dates: list[dict] = self.__getMonthsWithDocuments()
        for entry in available_dates:
            st = datetime.strptime(entry.get("luna", "9999-12"), "%Y-%m").date()
            if start <= st <= end:
                docs: dict = self.__getDocumentsForMonth(st.year, st.month)
                for doc in docs.values():
                    if pattern is not None and not pattern.search(doc.get("titlu", "")):
                        continue
                    try:
                        ids.append(int(doc.get("id")))
                    except (TypeError, ValueError):
                        # skip malformed ids
                        continue

        return ids

    # Generic
    def __getLocationData(self) -> list[dict]:
        """Return a list of location/apartment entries for the current session.

        Returns:
            list: Parsed response from `AjaxGetHomeAp`.
        """

        # AjaxGetHomeAp
        req = self.rm.forgeRequest("AjaxGetHomeAp", self.session, {})
        _, response = self.rm.executeRequest(req)
        return response

    def __getLocationDetails(self) -> dict:
        """Return detailed information about the current location/apartment.

        Returns:
            dict: Parsed response from `AjaxGetHomeApInfo`.
        """

        req = self.rm.forgeRequest("AjaxGetHomeApInfo", self.session, {})
        _, response = self.rm.executeRequest(req)
        return response

    def __getSplitSpendings(self, nmonths: int = 6) -> dict:
        """Fetch spending statistics split for the home across `nmonths`.

        Args:
            nmonths (int): Number of months to include in the statistics.

        Returns:
            dict: Parsed response from `AjaxGetHomeStat`.
        """

        req = self.rm.forgeRequest("AjaxGetHomeStat", self.session, {"months": nmonths})
        _, response = self.rm.executeRequest(req)
        return response

    # (home-related helpers implemented above)

    # Meters
    def __getIndexTimeframe(self) -> dict:
        """Return the index submission timeframes configuration.

        Returns:
            dict: Parsed response from `AjaxGetIndexLuni` containing timeframe info.
        """

        # AjaxGetIndexLuni
        req = self.rm.forgeRequest("AjaxGetIndexLuni", self.session, {})
        _, response = self.rm.executeRequest(req)
        return response

    def __getIndexForDate(self, year: int, month: int) -> dict:
        """Return index values for a specific year/month.

        Args:
            year (int): Year.
            month (int): Month.

        Returns:
            dict: Parsed response from `AjaxGetIndexContoare`.
        """

        # AjaxGetIndexContoare
        req = self.rm.forgeRequest(
            "AjaxGetIndexContoare",
            self.session,
            {"ymonth": date(year, month, 1).strftime("%Y-%m")},
        )
        _, response = self.rm.executeRequest(req)
        return response

    def canSendIndex(self, qdate: date | None = None) -> bool:
        """Return True if index submissions are allowed for `qdate`.

        If `qdate` is None the current date is used.

        Args:
            qdate (date|None): Optional date to test.

        Returns:
            bool: True if within the submission window.
        """

        timeframes = self.__getIndexTimeframe()
        if timeframes is None:
            return False

        if len(timeframes.keys()) == 0:
            return False

        currenttimeframe = timeframes.get("1", {})

        start_date = datetime.strptime(
            currenttimeframe.get("citiri_contoare_inceput", "9999-12-30"), "%Y-%m-%d"
        ).date()
        end_date = datetime.strptime(
            currenttimeframe.get("citiri_contoare_sfarsit", "9999-12-30"), "%Y-%m-%d"
        ).date()

        if type(qdate) is date:
            query_date = qdate
        else:
            query_date = date.today()

        return start_date <= query_date <= end_date

    # Payments
    def __getAllPaymentsRecipes(self):
        """Return all payment receipts (raw response from the payments endpoint).

        Returns:
            dict|list: Parsed response from `AjaxGetPlatiChitante` (shape depends on API).
        """

        # AjaxGetPlatiChitante
        req = self.rm.forgeRequest(
            "AjaxGetPlatiChitante",
            self.session,
            {},
        )
        _, response = self.rm.executeRequest(req)
        return response

    def getPaymentRecipe(self, year: int, month: int) -> list:
        """Return payment recipes for the specified month.

        Args:
            year (int): Year.
            month (int): Month.

        Returns:
            list: Matching payment recipes.
        """

        all_recipes = self.__getAllPaymentsRecipes()
        query = date(year, month, 1).strftime("%Y-%m")

        payload = []
        if type(all_recipes) is dict:
            for recipe in all_recipes.values():
                if recipe.get("luna", "9999-12") == query:
                    payload.append(recipe)

        return payload

    def __getAllLiabilities(self):
        """Return all liabilities (debts) for the session.

        Returns:
            dict|list: Parsed response from `AjaxGetPlatiDatorii`.
        """

        # AjaxGetPlatiDatorii
        req = self.rm.forgeRequest(
            "AjaxGetPlatiDatorii",
            self.session,
            {},
        )
        _, response = self.rm.executeRequest(req)
        return response

    def getLiabilities(self, year: int, month: int) -> list:
        """Return liabilities (debts) for a specific month.

        Args:
            year (int): Year.
            month (int): Month.

        Returns:
            list: Matching liabilities for the given month.
        """

        all_liabilities = self.__getAllLiabilities()
        query = date(year, month, 1).strftime("%Y-%m")

        payload = []
        if type(all_liabilities) is dict:
            for liability in all_liabilities.values():
                if liability.get("luna", "9999-12") == query:
                    payload.append(liability)

        return payload
