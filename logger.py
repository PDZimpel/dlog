from dotenv import load_dotenv
import os
from pathlib import Path
import csv

max_size=os.getenv("MAX_LOG_SIZE")

class Logger():
    '''
    
    Logger object, writes a csv formatted log based on a dict. 
    
    Usage:
        log('alias', value) -> records values on column 'alias'
        flush()             -> flushes values into file

    Each alias become a single column. Each flush creates a row.


    '''
    def __init__(self, filename: str):
        self._max_size= self._to_kilobytes(max_size)
        self._base=filename
        self._curr_file=0
        self._path=Path(f"{self._base}_{self._curr_file}.csv")
        self._data = {}

    def log(self, header: str, value: any):
        self._data[header] = value

    def flush(self):
        if not os.path.exists(self._path):
            self._create_headers_file()
        if os.path.getsize(self._path) > self._max_size:
            self._switch_log_file()
            self._create_headers_file()
        self._write_log()
        self._reset_data()

    def _create_headers_file(self):
        self._write(data=self._get_headers(), mode='w')

    def _to_kilobytes(self, val: str):
        return int(val) * (1 << 10)

    def _write_log(self, mode: str = 'a'):
        values = [self._data[key] for key in self._get_headers()]
        with open(self._path, mode) as f:
            writer = csv.writer(f)
            writer.writerow(values)
            f.flush()
 
    def _get_headers(self) -> list[str]:
        self._headers = list(self._data.keys())
        return self._headers
        
    def _write(self, mode: str, data: list[str]):
        with open(self._path, mode) as f:
            writer = csv.writer(f)
            writer.writerow(data)
            f.flush()

    def _switch_log_file(self):
        self._curr_file = (self._curr_file+1) % 2
        self._path=Path(f"{self._base}_{self._curr_file}.csv")

    def _reset_data(self):
        self._data=dict.fromkeys(self._headers, 0)