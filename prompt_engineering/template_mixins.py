"""
template_mixins.py — the class-level metaprogramming engine (native, stdlib-only).

Two mixins. A class that inherits both can grow its own ATTRIBUTES and METHODS at runtime FROM DATA
(dict/JSON specs), then render deterministically by running a fixed method sequence. There is NO notion of
"levels" (world/deity/agent…) in here — structure comes entirely from the payload you supply. Faithful
port of the legacy progenitor mixins, with pydantic dropped and per-instance state (no shared mutables).
"""

from typing import Any, Callable, Dict, List, Optional, Type


class TemplateAttributeMixin:
    """Manage template attributes: add values (or computed callables with a dependency graph) from data."""

    def add_attribute(self, name: str, value: Any, type_annotation: Optional[Type] = None,
                      description: Optional[str] = None, computed: bool = False,
                      dependencies: Optional[List[str]] = None):
        if not hasattr(self, "_attributes"):
            self._attributes = {}
        if not hasattr(self, "_attribute_dependencies"):
            self._attribute_dependencies = {}

        if type_annotation is None:
            type_annotation = Any if (callable(value) and not isinstance(value, type)) else type(value)

        self._attributes[name] = {"value": value, "type": type_annotation,
                                  "description": description or f"Attribute {name}", "computed": computed}
        if computed and dependencies:
            self._attribute_dependencies[name] = dependencies

        if computed and callable(value):
            if not hasattr(self.__class__, name):
                setattr(self.__class__, name, property(lambda self, v=value: v(self)))
        else:
            self.__dict__[name] = value

    def get_attribute(self, name: str) -> Any:
        if name in self.__dict__:
            return self.__dict__[name]
        if hasattr(self.__class__, name) and isinstance(getattr(self.__class__, name), property):
            return getattr(self, name)
        if name in self._attributes:
            info = self._attributes[name]
            return info["value"](self) if (info["computed"] and callable(info["value"])) else info["value"]
        raise AttributeError(f"Attribute {name} not found")

    def update_attribute(self, name: str, value: Any):
        if name not in self._attributes:
            raise AttributeError(f"Cannot update non-existent attribute {name}")
        self._attributes[name]["value"] = value
        if not self._attributes[name]["computed"]:
            self.__dict__[name] = value

    def get_all_attributes(self) -> Dict[str, Dict[str, Any]]:
        return self._attributes

    def get_dependencies(self, name: str) -> List[str]:
        return self._attribute_dependencies.get(name, [])

    def add_attribute_from_dict(self, attr: Dict[str, Any]):
        name = attr.get("name")
        if not name:
            raise ValueError("Attribute dict must contain 'name'")
        self.add_attribute(name, attr.get("value"), attr.get("type"), attr.get("description"),
                           attr.get("computed", False), attr.get("dependencies", []))


class TemplateMethodMixin:
    """Manage template methods: add methods (from a callable OR a code string), sequence them, and render
    by executing the sequence in order — the deterministic part."""

    def add_method(self, name: str, func: Callable, description: Optional[str] = None,
                   parameters: Optional[List[str]] = None, return_type: Optional[Type] = None,
                   add_to_sequence: bool = False):
        if not hasattr(self, "_methods"):
            self._methods = {}
        if not hasattr(self, "_template_sequence"):
            self._template_sequence = []
        self._methods[name] = {"func": func, "description": description or f"Method {name}",
                               "parameters": parameters or [], "return_type": return_type}
        self.__dict__[name] = func.__get__(self, self.__class__)
        if add_to_sequence:
            self._template_sequence.append(name)

    def get_method(self, name: str) -> Callable:
        if name in self.__dict__ and callable(self.__dict__[name]):
            return self.__dict__[name]
        if name in self._methods:
            return self._methods[name]["func"].__get__(self, self.__class__)
        if hasattr(self.__class__, name) and callable(getattr(self.__class__, name)):
            return getattr(self, name)
        raise AttributeError(f"Method {name} not found")

    def get_all_methods(self) -> Dict[str, Dict[str, Any]]:
        return self._methods

    def get_template_sequence(self) -> List[str]:
        return self._template_sequence

    def set_template_sequence(self, sequence: List[str]):
        for name in sequence:
            if name not in self._methods and name not in self.__dict__ and not hasattr(self.__class__, name):
                raise ValueError(f"Method {name} in template sequence does not exist")
        self._template_sequence = sequence

    def add_method_from_dict(self, method: Dict[str, Any]):
        name = method.get("name")
        if not name:
            raise ValueError("Method dict must contain 'name'")
        func = method.get("func")
        if isinstance(func, str):                       # func as a code STRING → a real method (data → behavior)
            import textwrap
            ns: Dict[str, Any] = {}
            exec(f"def {name}(self, *args, **kwargs):\n{textwrap.indent(func, '    ')}", globals(), ns)
            func = ns[name]
        elif not callable(func):
            raise ValueError(f"Function for method {name} must be callable or code string")
        self.add_method(name, func, method.get("description"), method.get("parameters", []),
                        method.get("return_type"), method.get("add_to_sequence", False))

    def execute_template_sequence(self) -> str:
        """Run the sequence in order, join non-empty results. SAME inputs → SAME prompt (the guarantee)."""
        results = []
        for method_name in self._template_sequence:
            if method_name in self.__dict__ and callable(self.__dict__[method_name]):
                method = self.__dict__[method_name]
            elif method_name in self._methods:
                method = self._methods[method_name]["func"].__get__(self, self.__class__)
            elif hasattr(self, method_name):
                method = getattr(self, method_name)
            else:
                raise AttributeError(f"Method {method_name} not found")
            result = method()
            if result:
                results.append(result)
        return "\n\n".join(results)
