"""D1: three functions share {store, root, index}; the other two share only two names."""


def read(store, root, index, name):
    return store, root, index, name


def write(store, root, index, payload):
    return store, root, index, payload


def drop(self, store, root, index):
    return store, root, index


def other(store, root, flag):
    return store, root, flag


def another(store, root, mode):
    return store, root, mode
