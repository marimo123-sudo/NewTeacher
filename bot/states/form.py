from aiogram.fsm.state import State, StatesGroup


class AddEvent(StatesGroup):
    name = State()
    group_selection = State()
    description = State()
    location = State()
    image = State()
    confirm = State()


class AddGroup(StatesGroup):
    name = State()
    description = State()


class AddUser(StatesGroup):
    credentials = State()
    gender = State()
    biography = State()


class EditEvent(StatesGroup):
    name = State()
    description = State()
    location = State()
    image = State()


class EditGroup(StatesGroup):
    name = State()
    description = State()


class ConnectUserToGroup(StatesGroup):
    connect = State()
