from .data_manager import DataManager
import uuid

class ModelBase:
    _filename = ""
    
    def __init__(self, **kwargs):
        self.id = kwargs.get('id', str(uuid.uuid4()))
    
    def to_dict(self):
        return {k: v for k, v in self.__dict__.items() if not k.startswith('_')}

    @classmethod
    def get_all(cls):
        data = DataManager.load(cls._filename)
        return [cls(**item) for item in data]

    @classmethod
    def get_by_id(cls, item_id):
        items = cls.get_all()
        for item in items:
            if item.id == item_id:
                return item
        return None

    def save(self):
        items = self.get_all()
        updated = False
        for i, item in enumerate(items):
            if item.id == self.id:
                items[i] = self
                updated = True
                break
        if not updated:
            items.append(self)
        DataManager.save(self._filename, [item.to_dict() for item in items])

    def delete(self):
        items = self.get_all()
        items = [item for item in items if item.id != self.id]
        DataManager.save(self._filename, [item.to_dict() for item in items])
