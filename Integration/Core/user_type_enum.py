from enum import Enum

class UserType(Enum):
  SuperAdmin = 1
  SolarAdmin = 2
  HybridAdmin = 3
  SolarHybridAdmin = 4
  User = 5
  InventoryAdmin = 6
  StoreManager = 7
  InvEmployee = 8
  InvContractualEmp = 9