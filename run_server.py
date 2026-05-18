python - <<'PY'
from pymodbus.server import StartTcpServer
from pymodbus.simulator import DataType, SimData, SimDevice

block = SimData(address=0, count=2000, values=0, datatype=DataType.REGISTERS)
device = SimDevice(id=1, simdata=[block], use_bit_addressing=True)

StartTcpServer(context=device, address=("127.0.0.1", 5020))
PY