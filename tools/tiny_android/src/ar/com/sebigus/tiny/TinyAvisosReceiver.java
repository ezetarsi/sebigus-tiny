package ar.com.sebigus.tiny;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Build;
import android.util.Log;

/**
 * Recibe la alarma del aviso de cada día (ver TinyAvisos) y lo muestra; después pone la del día siguiente, salvo que
 * ya se hayan ignorado TinyAvisos.MAXIMO_SEGUIDOS seguidos (ahí se calla hasta que se vuelva a abrir el juego).
 * También recibe el aviso de Android de que el celular se reinició: las alarmas se pierden al apagarlo y hay que
 * volver a ponerlas. Tocar el aviso abre el juego.
 */
public class TinyAvisosReceiver extends BroadcastReceiver {
	@Override
	public void onReceive(Context c, Intent intent) {
		SharedPreferences p = c.getSharedPreferences(TinyAvisos.PREFS, Context.MODE_PRIVATE);
		if (!p.getBoolean("activo", false)) {
			return;
		}
		String accion = intent != null ? intent.getAction() : null;
		if (Intent.ACTION_BOOT_COMPLETED.equals(accion)) {
			// (si hoy ya se jugó, el próximo es mañana; si no, la próxima vez que sea la hora)
			if (p.getInt("seguidos", 0) < TinyAvisos.MAXIMO_SEGUIDOS) {
				TinyAvisos.proximo(c, p.getInt("jugado", 0) == TinyAvisos.hoy());
			}
			return;
		}
		if (!TinyAvisos.ACCION.equals(accion)) {
			return;
		}
		int seguidos = p.getInt("seguidos", 0) + 1;
		p.edit().putInt("seguidos", seguidos).apply();
		if (TinyAvisos.permitidos(c)) {
			mostrar(c, p);
		}
		if (seguidos < TinyAvisos.MAXIMO_SEGUIDOS) {
			TinyAvisos.proximo(c, true);
		}
	}

	private void mostrar(Context c, SharedPreferences p) {
		NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
		if (nm == null) {
			return;
		}
		if (Build.VERSION.SDK_INT >= 26) {
			nm.createNotificationChannel(new NotificationChannel(TinyAvisos.CANAL, "Aviso de cada día",
					NotificationManager.IMPORTANCE_DEFAULT));
		}
		// El ícono chico: el corazón blanco que deja la exportación (addons/tiny_android); si no está, el de la app.
		int icono = c.getResources().getIdentifier("ic_stat_tiny", "drawable", c.getPackageName());
		if (icono == 0) {
			icono = c.getApplicationInfo().icon;
		}
		Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(c, TinyAvisos.CANAL)
				: new Notification.Builder(c);
		b.setSmallIcon(icono).setContentTitle(p.getString("titulo", "Tiny")).setContentText(p.getString("texto", ""))
				.setAutoCancel(true).setColor(0xFFF26FB5);
		Intent abrir = c.getPackageManager().getLaunchIntentForPackage(c.getPackageName());
		if (abrir != null) {
			b.setContentIntent(PendingIntent.getActivity(c, TinyAvisos.ID, abrir,
					PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
		}
		nm.notify(TinyAvisos.ID, b.build());
		Log.i(TinyAvisos.TAG, "aviso mostrado");
	}
}
