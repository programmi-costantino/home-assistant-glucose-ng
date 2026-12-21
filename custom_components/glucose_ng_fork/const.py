
DOMAIN = "glucose_ng_fork"

CONF_SHARED_SECRET = "shared_secret"
CONF_NAME = "name"
CONF_URL_PREFIX = "url_prefix"
CONF_LOW = "threshold_low"
CONF_HIGH = "threshold_high"
CONF_RATE_DROP = "rate_drop"
CONF_MAX_PAYLOAD_KB = "max_payload_kb"

DEFAULT_NAME = "Glucosa"
DEFAULT_URL_PREFIX = "hagng"
DEFAULT_LOW = 70.0
DEFAULT_HIGH = 180.0
DEFAULT_RATE_DROP = 3.0  # mg/dL/min
DEFAULT_MAX_PAYLOAD_KB = 512   # default max size of an uploader POST body
MIN_MAX_PAYLOAD_KB = 16
MAX_MAX_PAYLOAD_KB = 16384     # 16 MB, Home Assistant's own request cap

SIGNAL_NEW_READING = "glucose_ng_new_reading"
SIGNAL_NEW_TREATMENT = "glucose_ng_new_treatment"
SIGNAL_NEW_DEVICESTATUS = "glucose_ng_new_devicestatus"
