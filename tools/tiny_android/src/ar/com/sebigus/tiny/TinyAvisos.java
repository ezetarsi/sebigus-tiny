package ar.com.sebigus.tiny;

import android.app.Activity;
import android.app.AlarmManager;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.os.Build;
import android.util.Log;

import org.godotengine.godot.Godot;
import org.godotengine.godot.plugin.GodotPlugin;
import org.godotengine.godot.plugin.SignalInfo;
import org.godotengine.godot.plugin.UsedByGodot;

import java.util.Calendar;
import java.util.HashSet;
import java.util.Set;

/**
 * El aviso de cada día: "tu sobre de figuritas te espera". Pedido de Ezequiel (22/12/2026): "Notificaciones para que
 * el usuario entre todos los días a cumplir el objetivo".
 *
 * Es un aviso local: una alarma de Android que dispara TinyAvisosReceiver. No hay servidor, ni Firebase, ni ningún
 * identificador: no sale nada del celular. Cómo se cuida a los chicos (decisiones mías, ver scripts/avisos.gd):
 * - apagado de entrada: lo prende una persona grande desde los ajustes, y recién ahí Android pide su permiso;
 * - a lo sumo uno por día, a una hora fija de la tarde, y solo si ese día no se abrió el juego (cada vez que se abre,
 *   el juego llama a programar(), que corre el próximo a mañana y saca el de hoy si estaba a la vista);
 * - si se ignoran MAXIMO_SEGUIDOS días seguidos, no se avisa más hasta que se vuelva a abrir el juego.
 *
 * Lo mínimo: permitidos(), pedirPermiso() (contesta la señal "permiso"), activos(), programar(hora, minuto, título,
 * texto) y cancelar(). Lo elegido queda en las preferencias de la app (hay que recordarlo para volver a poner la
 * alarma cuando el celular se reinicia). Se compila con tools/tiny_android/build.py.
 */
public class TinyAvisos extends GodotPlugin {
	static final String TAG = "TinyAvisos";
	static final String PREFS = "tiny_avisos";
	static final String ACCION = "ar.com.sebigus.tiny.AVISO_DIARIO";
	static final String CANAL = "tiny_diario";
	static final String PERMISO = "android.permission.POST_NOTIFICATIONS";
	static final int ID = 7301;
	static final int PEDIDO = 7302;
	static final int MAXIMO_SEGUIDOS = 3;

	public TinyAvisos(Godot godot) {
		super(godot);
	}

	@Override
	public String getPluginName() {
		return "TinyAvisos";
	}

	@Override
	public Set<SignalInfo> getPluginSignals() {
		Set<SignalInfo> signals = new HashSet<>();
		signals.add(new SignalInfo("permiso", Boolean.class)); // se contestó el permiso de Android: si se pueden mostrar
		return signals;
	}

	/** Si Android deja mostrar avisos de esta app (el permiso de Android 13 en adelante y que no estén apagados). */
	static boolean permitidos(Context c) {
		if (Build.VERSION.SDK_INT >= 33 && c.checkSelfPermission(PERMISO) != PackageManager.PERMISSION_GRANTED) {
			return false;
		}
		NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
		return nm != null && nm.areNotificationsEnabled();
	}

	@UsedByGodot
	public boolean permitidos() {
		Activity a = getActivity();
		return a != null && permitidos(a);
	}

	/** Pide el permiso de Android (si hace falta) y contesta con la señal "permiso". */
	@UsedByGodot
	public void pedirPermiso() {
		final Activity a = getActivity();
		if (a == null) {
			emitSignal("permiso", false);
			return;
		}
		if (Build.VERSION.SDK_INT >= 33 && a.checkSelfPermission(PERMISO) != PackageManager.PERMISSION_GRANTED) {
			a.runOnUiThread(() -> a.requestPermissions(new String[] {PERMISO}, PEDIDO));
			return;
		}
		emitSignal("permiso", permitidos(a));
	}

	@Override
	public void onMainRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
		if (requestCode != PEDIDO) {
			return;
		}
		Activity a = getActivity();
		boolean si = a != null && permitidos(a);
		Log.i(TAG, "permiso de avisos: " + si);
		emitSignal("permiso", si);
	}

	/** Si los avisos están prendidos (lo que se eligió en el juego). */
	@UsedByGodot
	public boolean activos() {
		Activity a = getActivity();
		return a != null && a.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getBoolean("activo", false);
	}

	/**
	 * Prende los avisos (o, si ya estaban, anota que hoy se abrió el juego): el próximo sale mañana a esa hora, y el
	 * de hoy, si estaba a la vista, se saca.
	 */
	@UsedByGodot
	public void programar(int hora, int minuto, String titulo, String texto) {
		Activity a = getActivity();
		if (a == null) {
			return;
		}
		a.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putBoolean("activo", true).putInt("hora", hora)
				.putInt("minuto", minuto).putString("titulo", titulo).putString("texto", texto).putInt("seguidos", 0)
				.putInt("jugado", hoy()).apply();
		NotificationManager nm = (NotificationManager) a.getSystemService(Context.NOTIFICATION_SERVICE);
		if (nm != null) {
			nm.cancel(ID);
		}
		proximo(a, true);
	}

	/** Apaga los avisos. */
	@UsedByGodot
	public void cancelar() {
		Activity a = getActivity();
		if (a == null) {
			return;
		}
		a.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putBoolean("activo", false).apply();
		AlarmManager am = (AlarmManager) a.getSystemService(Context.ALARM_SERVICE);
		if (am != null) {
			am.cancel(intento(a));
		}
		NotificationManager nm = (NotificationManager) a.getSystemService(Context.NOTIFICATION_SERVICE);
		if (nm != null) {
			nm.cancel(ID);
		}
		Log.i(TAG, "avisos apagados");
	}

	/** El día de hoy, como un número (año y día del año). */
	static int hoy() {
		Calendar c = Calendar.getInstance();
		return c.get(Calendar.YEAR) * 1000 + c.get(Calendar.DAY_OF_YEAR);
	}

	/**
	 * Pone la alarma del próximo aviso: mañana a la hora elegida (`maniana`) o la próxima vez que sea esa hora. Es una
	 * alarma inexacta (no pide ningún permiso especial): Android la puede correr un rato.
	 */
	static void proximo(Context c, boolean maniana) {
		SharedPreferences p = c.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
		Calendar cal = Calendar.getInstance();
		long ahora = cal.getTimeInMillis();
		cal.set(Calendar.HOUR_OF_DAY, p.getInt("hora", 17));
		cal.set(Calendar.MINUTE, p.getInt("minuto", 30));
		cal.set(Calendar.SECOND, 0);
		cal.set(Calendar.MILLISECOND, 0);
		if (maniana || cal.getTimeInMillis() <= ahora) {
			cal.add(Calendar.DAY_OF_YEAR, 1);
		}
		AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
		if (am == null) {
			return;
		}
		am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, cal.getTimeInMillis(), intento(c));
		Log.i(TAG, "próximo aviso: " + cal.getTime());
	}

	static PendingIntent intento(Context c) {
		Intent i = new Intent(c, TinyAvisosReceiver.class).setAction(ACCION);
		return PendingIntent.getBroadcast(c, ID, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
	}
}
