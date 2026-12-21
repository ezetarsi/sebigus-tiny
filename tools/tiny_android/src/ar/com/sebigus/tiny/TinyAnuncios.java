package ar.com.sebigus.tiny;

import android.app.Activity;
import android.util.Log;

import com.google.android.gms.ads.AdError;
import com.google.android.gms.ads.AdRequest;
import com.google.android.gms.ads.AgeRestrictedTreatment;
import com.google.android.gms.ads.FullScreenContentCallback;
import com.google.android.gms.ads.LoadAdError;
import com.google.android.gms.ads.MobileAds;
import com.google.android.gms.ads.OnUserEarnedRewardListener;
import com.google.android.gms.ads.RequestConfiguration;
import com.google.android.gms.ads.rewarded.RewardItem;
import com.google.android.gms.ads.rewarded.RewardedAd;
import com.google.android.gms.ads.rewarded.RewardedAdLoadCallback;

import org.godotengine.godot.Godot;
import org.godotengine.godot.plugin.GodotPlugin;
import org.godotengine.godot.plugin.SignalInfo;
import org.godotengine.godot.plugin.UsedByGodot;

import java.util.HashSet;
import java.util.Set;

/**
 * Los anuncios que el jugador elige mirar a cambio de algo ("recompensados"), con la biblioteca de anuncios de Google
 * (AdMob). Decisión de Ezequiel (21/12/2026): "La app gratis, pero podríamos poner anuncios [...] que pueda ver un
 * anuncio para retomar la carrera"; y "Ok para el SDK".
 *
 * Lo que pide la política de Familias de Google Play, y cómo se cumple acá:
 * - todos los jugadores se tratan como chicos: cada pedido sale con el tratamiento de edad CHILD y con contenido apto
 *   para todos (G), que se fijan ANTES de iniciar la biblioteca; con eso no hay anuncios por intereses;
 * - nada se inicia hasta que el juego llama a iniciar() (lo hace scripts/anuncios.gd al entrar a la Carrera);
 * - el permiso del identificador de publicidad se saca del manifiesto (addons/tiny_android/export_plugin.gd).
 *
 * Lo mínimo: iniciar(unidad), hay(), mostrar(), y las señales "listo" (terminó de cargar: hay o no hay anuncio) y
 * "cerrado" (se cerró el anuncio: si se lo miró entero). Después de cada anuncio se carga el siguiente.
 * Se compila con tools/tiny_android/build.py -> addons/tiny_android/bin/tiny_android.jar.
 */
public class TinyAnuncios extends GodotPlugin {
	private static final String TAG = "TinyAnuncios";

	private boolean iniciado = false;
	private boolean cargando = false;
	private boolean gano = false;
	private String unidad = "";
	private RewardedAd anuncio = null;

	public TinyAnuncios(Godot godot) {
		super(godot);
	}

	@Override
	public String getPluginName() {
		return "TinyAnuncios";
	}

	@Override
	public Set<SignalInfo> getPluginSignals() {
		Set<SignalInfo> signals = new HashSet<>();
		signals.add(new SignalInfo("listo", Boolean.class));   // terminó de cargar: si hay un anuncio para mostrar
		signals.add(new SignalInfo("cerrado", Boolean.class)); // se cerró el anuncio: si se lo miró entero
		return signals;
	}

	/** Inicia la biblioteca (una vez) con todos los jugadores tratados como chicos y empieza a cargar un anuncio. */
	@UsedByGodot
	public void iniciar(final String unidadRecompensa) {
		final Activity activity = getActivity();
		if (activity == null) {
			return;
		}
		activity.runOnUiThread(() -> {
			unidad = unidadRecompensa;
			if (iniciado) {
				cargarAhora(activity);
				return;
			}
			iniciado = true;
			try {
				MobileAds.setRequestConfiguration(new RequestConfiguration.Builder()
						.setAgeRestrictedTreatment(AgeRestrictedTreatment.CHILD)
						.setMaxAdContentRating(RequestConfiguration.MAX_AD_CONTENT_RATING_G)
						.build());
				MobileAds.initialize(activity, status -> {
					Log.i(TAG, "biblioteca de anuncios iniciada (trato de chicos, contenido G)");
					cargarAhora(activity);
				});
			} catch (Throwable e) {
				Log.w(TAG, "no se pudo iniciar la biblioteca de anuncios: " + e);
				iniciado = false;
			}
		});
	}

	/** Si hay un anuncio cargado, listo para mostrar. */
	@UsedByGodot
	public boolean hay() {
		return anuncio != null;
	}

	/** Muestra el anuncio cargado. Al cerrarse avisa con "cerrado" (si se lo miró entero) y carga el que sigue. */
	@UsedByGodot
	public void mostrar() {
		final Activity activity = getActivity();
		if (activity == null) {
			emitSignal("cerrado", false);
			return;
		}
		activity.runOnUiThread(() -> {
			final RewardedAd este = anuncio;
			anuncio = null; // (un anuncio se muestra una sola vez)
			if (este == null) {
				emitSignal("cerrado", false);
				cargarAhora(activity);
				return;
			}
			gano = false;
			este.setFullScreenContentCallback(new FullScreenContentCallback() {
				@Override
				public void onAdDismissedFullScreenContent() {
					emitSignal("cerrado", gano);
					cargarAhora(activity);
				}

				@Override
				public void onAdFailedToShowFullScreenContent(AdError error) {
					Log.w(TAG, "el anuncio no se pudo mostrar: " + error.getCode());
					emitSignal("cerrado", false);
					cargarAhora(activity);
				}
			});
			este.show(activity, new OnUserEarnedRewardListener() {
				@Override
				public void onUserEarnedReward(RewardItem premio) {
					gano = true;
				}
			});
		});
	}

	private void cargarAhora(final Activity activity) {
		if (!iniciado || cargando || anuncio != null || unidad.isEmpty()) {
			return;
		}
		cargando = true;
		RewardedAd.load(activity, unidad, new AdRequest.Builder().build(), new RewardedAdLoadCallback() {
			@Override
			public void onAdLoaded(RewardedAd cargado) {
				cargando = false;
				anuncio = cargado;
				emitSignal("listo", true);
			}

			@Override
			public void onAdFailedToLoad(LoadAdError error) {
				cargando = false;
				anuncio = null;
				Log.w(TAG, "no hay anuncio para mostrar: " + error.getCode());
				emitSignal("listo", false);
			}
		});
	}
}
