"""Convert Python dictionaries and lists into XML strings."""

# Note 1: ElementTree formats output without adding a package dependency.
import xml.etree.ElementTree as ET
from typing import Any, Literal

# Note 2: Any and Literal describe flexible values and fixed XML tokens.


# Note 3: The instance exposes compact and readable renderings of its input.
class XMLConverter:
	"""Converts a Python dictionary or list to an XML string.

	Parameters
	----------
	my_dict : dict[str, Any]
		The data structure to convert to XML.
	root_node : str or None, optional
		The tag name for the root XML element. If ``None``, defaults to
		``"objects"`` and list items use the singular form (trailing ``s``
		stripped). Default is ``None``.
	use_xml_header : bool, optional
		When ``True``, prepends the XML declaration
		``<?xml version="1.0" encoding="UTF-8" standalone="yes"?>`` to
		both output strings. Default is ``False``.

	Examples
	--------
	>>> from data_to_xml.xml_converter import XMLConverter
	>>> converter = XMLConverter(my_dict={"name": "Alice"}, root_node="person")
	>>> converter.minified_xml
	'<person><name>Alice</name></person>'
	"""

	def __init__(
		self,
		my_dict: dict[str, Any],
		root_node: str | None = None,
		use_xml_header: bool = False,
	) -> None:
		# Note 4: Building once keeps both renderings consistent with this input.
		# Note 5: An empty prefix keeps the XML declaration optional.
		xml_heading: str = ""
		# Note 6: Include a declaration only when the caller opts in.
		if use_xml_header:
			xml_heading: str = (
				r'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
			)
		# Note 7: The compact form is the source for both stored renderings.
		self._minified_xml: str = xml_heading + self.data_to_xml(
			my_dict=my_dict, root_node=root_node
		)

		# Note 8: ElementTree formats a parsed copy, preserving compact output.
		element: ET.Element = ET.XML(text=self._minified_xml)
		# Note 9: Indentation adds readable whitespace between elements.
		ET.indent(tree=element, space="\t")

		# Note 10: UTF-8 encoding followed by decoding produces the public str.
		self._formatted_xml: str = (
			xml_heading
			+ "\n"
			+ ET.tostring(element=element, encoding="UTF-8").decode(encoding="UTF-8")
		)

	@property
	def minified_xml(self) -> str:
		"""Str : The XML string with no whitespace formatting or newlines."""
		return self._minified_xml

	@property
	def formatted_xml(self) -> str:
		"""Str : The XML string with tab indentation and newlines."""
		return self._formatted_xml

	def data_to_xml(
		self,
		my_dict: dict[str, Any] | list[Any],
		root_node: str | None = None,
	) -> str:
		"""Recursively convert a dict or list to an XML string.

		Dictionary keys prefixed with ``@`` are treated as XML attributes on
		the enclosing element rather than child elements.

		Parameters
		----------
		my_dict : dict[str, Any] or list[Any]
			The data to convert. Dicts produce element trees; lists produce
			repeated sibling elements named after ``root_node``.
		root_node : str or None, optional
			The tag name to wrap this node in. When ``None`` the root tag
			defaults to ``"objects"`` and list items use the singular form
			(trailing ``s`` stripped). Default is ``None``.

		Returns
		-------
		str
			The XML fragment string for this node and all its descendants.

		Examples
		--------
		>>> converter = XMLConverter.__new__(XMLConverter)
		>>> converter.data_to_xml({"age": 30}, root_node="person")
		'<person><age>30</age></person>'
		"""
		# Note 11: Recursion mirrors nested input values in the generated tree.
		# Note 12: Named dictionaries need wrappers; top-level lists do not.
		wrap: bool = False if root_node is None or isinstance(my_dict, list) else True
		# Note 13: The fallback lets callers omit a top-level tag name.
		root: None | Any | Literal["objects"] = (
			"objects" if root_node is None else root_node
		)
		# Note 14: A trailing "s" is removed for inferred list-item tags.
		root_singular: Any | str | None = (
			root[:-1] if "s" == root[-1] and root_node is None else root
		)
		# Note 15: Local accumulators keep sibling recursive calls independent.
		xml: str = ""
		attr: str = ""
		children: list[Any] = []

		# Note 16: A mapping contributes attributes and children to one element.
		if isinstance(my_dict, dict):
			# Note 17: Insertion order preserves field order in the output.
			for key, value in my_dict.items():
				# Note 18: The @ prefix routes a field to the parent's attributes.
				if key[0] == "@":
					# Note 19: Attributes belong in the opening tag, not as nodes.
					attr = f'{attr} {key[1::]} ="{str(object=value)}"'
				# Note 20: A nested mapping starts a nested element tree.
				elif isinstance(value, dict):
					# Note 21: Recursion handles mappings at any nesting depth.
					children.append(self.data_to_xml(my_dict=value, root_node=key))
				# Note 22: A list expands into repeated sibling elements.
				elif isinstance(value, list):
					children.append(self.data_to_xml(my_dict=value, root_node=key))
				# Note 23: Scalar values are leaves and need no recursion.
				else:
					# Note 24: The key names this leaf and the value is its text.
					xml = f"<{key}>{str(object=value)}</{key}>"
					# Note 25: Store fragments until the parent can be assembled.
					children.append(xml)

		# Note 26: A list represents repeated elements, not one container.
		if isinstance(my_dict, list):
			# Note 27: Each entry becomes one sibling with the selected item tag.
			for value in my_dict:
				# Note 28: Recursion also handles nested lists and dictionaries.
				children.append(
					self.data_to_xml(my_dict=value, root_node=root_singular)
				)

		# Note 29: Empty elements self-close; others need a later closing tag.
		end_tag: Literal[">"] | Literal["/>"] = ">" if 0 < len(children) else "/>"

		# Note 30: Dictionaries need wrappers; list fragments get tags upstream.
		if wrap or isinstance(my_dict, dict):
			xml = f"<{root}{attr}{end_tag}"

		# Note 31: An empty list has no child fragments to append.
		if 0 < len(children):
			# Note 32: Iteration preserves the source order of fragments.
			for child in children:
				# Note 33: Each fragment contributes to the current parent's text.
				xml = xml + child

			# Note 34: Only wrapped nodes need a matching close tag.
			if wrap or isinstance(my_dict, dict):
				# Note 35: The closing tag matches the name used by the opener.
				xml = f"{xml}</{root}>"

		# Note 36: One string return makes recursive calls composable.
		return xml


# Note 37: This helper separates file output from XML creation.
def write_xml_file(xml: str, f_name: str = "min.xml") -> None:
	"""Write an XML string to a file.

	Parameters
	----------
	xml : str
		The XML string to write.
	f_name : str, optional
		Destination file path. Default is ``"min.xml"``.
	"""
	# Note 38: The context manager closes the file even if writing raises.
	with open(file=f_name, mode="w+") as f:
		f.write(xml)
