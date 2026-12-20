from functools import wraps
from cached_method import cached_method


def patch_cached_method() -> bool:
    """
    Corrige le problème de durée de vie des instances
    lors des appels aux méthodes mises en cache.

    Précondition :
        La dépendance cached_method est installée.

    Postcondition :
        Les méthodes mises en cache peuvent être appelées
        sur des objets temporaires.

        Le mécanisme de mémoïsation original est conservé.

        Renvoie True si le correctif vient d'être appliqué,
        False s'il est déjà actif.

    Complexité temporelle :
        O(1) pour l'installation du correctif.
    """

    if getattr(cached_method, "_patched", False):
        return False

    original_get = cached_method.__get__

    def patched_get(self, instance, owner=None):

        method = original_get(self, instance, owner)

        if instance is None:
            return method

        @wraps(method)
        def bound_method(*args, **kwargs):
            _ = instance
            return method(*args, **kwargs)

        bound_method.cache_info = method.cache_info
        bound_method.cache_clear = method.cache_clear
        bound_method.cache_parameters = method.cache_parameters

        return bound_method

    def patched_set(self, instance, value):
        instance.__dict__[self.methname] = value

    def patched_delete(self, instance):
        try:
            del instance.__dict__[self.methname]
        except KeyError:
            raise AttributeError(self.methname) from None

    cached_method.__get__ = patched_get
    cached_method.__set__ = patched_set
    cached_method.__delete__ = patched_delete

    cached_method._patched = True

    return True