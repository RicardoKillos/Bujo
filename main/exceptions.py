class BujoError(Exception):
    pass


class EmptyNameError(BujoError):
    pass


class EntryNotFoundError(BujoError):
    pass
  
class InvalidTaskTransitionError(BujoError):
    pass

class InvalidDateError(BujoError):
    pass

class InvalidEntryTypeError(BujoError):
    
    pass
    
class EntryAlreadyExistsError(BujoError):
    pass
