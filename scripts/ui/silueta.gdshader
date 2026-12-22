shader_type canvas_item;
// La silueta de una figurita que todavía falta en el álbum (ver AlbumPanel): toda de un color, con la forma de la
// figurita.

uniform vec4 tinte : source_color = vec4(0.79, 0.70, 0.95, 0.85);

void fragment() {
	COLOR = vec4(tinte.rgb, texture(TEXTURE, UV).a * tinte.a);
}
