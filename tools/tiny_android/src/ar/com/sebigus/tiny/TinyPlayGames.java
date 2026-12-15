package ar.com.sebigus.tiny;

import android.app.Activity;
import android.util.Log;

import com.google.android.gms.games.AuthenticationResult;
import com.google.android.gms.games.PlayGames;
import com.google.android.gms.games.PlayGamesSdk;
import com.google.android.gms.tasks.Task;

import org.godotengine.godot.Godot;
import org.godotengine.godot.plugin.GodotPlugin;
import org.godotengine.godot.plugin.SignalInfo;
import org.godotengine.godot.plugin.UsedByGodot;

import java.util.HashSet;
import java.util.Set;

/**
 * Las tablas de Google Play Games para Tiny: lo mínimo (sesión, mandar un puntaje y abrir las tablas).
 *
 * Por qué es propio y no el plugin "GodotPlayGameServices": Play Games v2 intenta entrar con la cuenta del celular
 * apenas se inicia su SDK, y en este juego (chicos y grandes) eso solo puede pasar después de la pantalla de edad.
 * Aquel plugin pide los clientes de Play Games al crearse, cuando arranca la app: con el SDK sin iniciar, falla y
 * no se carga (visto en el celular el 01/12/2026 con la build 0.17.0). Acá no se toca nada de Play Games hasta que
 * el juego llama a iniciar() (lo hace scripts/ranking.gd, solo para quien pasó la pantalla de edad como grande).
 *
 * Se compila con tools/tiny_android/build.py -> addons/tiny_android/bin/tiny_android.jar.
 */
public class TinyPlayGames extends GodotPlugin {
	private static final String TAG = "TinyPlayGames";
	private static final int PEDIDO_TABLAS = 9004;

	private boolean iniciado = false;

	public TinyPlayGames(Godot godot) {
		super(godot);
	}

	@Override
	public String getPluginName() {
		return "TinyPlayGames";
	}

	@Override
	public Set<SignalInfo> getPluginSignals() {
		Set<SignalInfo> signals = new HashSet<>();
		signals.add(new SignalInfo("sesion", Boolean.class)); // si hay sesión de Play Games (después de iniciar o entrar)
		return signals;
	}

	/** Inicia el SDK (una vez) y pregunta si hay sesión: contesta con la señal "sesion". */
	@UsedByGodot
	public void iniciar() {
		final Activity activity = getActivity();
		if (activity == null) {
			emitSignal("sesion", false);
			return;
		}
		activity.runOnUiThread(() -> {
			try {
				if (!iniciado) {
					PlayGamesSdk.initialize(activity.getApplicationContext());
					iniciado = true;
				}
				avisar(PlayGames.getGamesSignInClient(activity).isAuthenticated());
			} catch (Exception e) {
				Log.w(TAG, "no se pudo iniciar Play Games", e);
				emitSignal("sesion", false);
			}
		});
	}

	/** Pide entrar a Play Games (muestra el cartel de Google): contesta con la señal "sesion". */
	@UsedByGodot
	public void entrar() {
		final Activity activity = getActivity();
		if (activity == null || !iniciado) {
			emitSignal("sesion", false);
			return;
		}
		activity.runOnUiThread(() -> {
			try {
				avisar(PlayGames.getGamesSignInClient(activity).signIn());
			} catch (Exception e) {
				Log.w(TAG, "no se pudo pedir la sesión", e);
				emitSignal("sesion", false);
			}
		});
	}

	/** Manda un puntaje a una tabla (el id es el de Play Console). */
	@UsedByGodot
	public void mandar(final String tabla, final int valor) {
		final Activity activity = getActivity();
		if (activity == null || !iniciado) {
			return;
		}
		activity.runOnUiThread(() -> {
			try {
				PlayGames.getLeaderboardsClient(activity).submitScore(tabla, (long) valor);
			} catch (Exception e) {
				Log.w(TAG, "no se pudo mandar el puntaje", e);
			}
		});
	}

	/** Abre la pantalla de Google con todas las tablas del juego. */
	@UsedByGodot
	public void abrirTablas() {
		final Activity activity = getActivity();
		if (activity == null || !iniciado) {
			return;
		}
		activity.runOnUiThread(() -> {
			try {
				PlayGames.getLeaderboardsClient(activity).getAllLeaderboardsIntent()
						.addOnSuccessListener(intent -> activity.startActivityForResult(intent, PEDIDO_TABLAS))
						.addOnFailureListener(e -> Log.w(TAG, "no se pudieron abrir las tablas", e));
			} catch (Exception e) {
				Log.w(TAG, "no se pudieron abrir las tablas", e);
			}
		});
	}

	private void avisar(Task<AuthenticationResult> tarea) {
		tarea.addOnCompleteListener(t -> {
			boolean dentro = t.isSuccessful() && t.getResult() != null && t.getResult().isAuthenticated();
			emitSignal("sesion", dentro);
		});
	}
}
