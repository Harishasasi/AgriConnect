package com.agriconnect.presentation.theme

import android.app.Activity
import android.os.Build
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.dynamicDarkColorScheme
import androidx.compose.material3.dynamicLightColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.SideEffect
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalView
import androidx.core.view.WindowCompat

// ─── Light Color Scheme ────────────────────────────────────────────────────
private val AgriLightColorScheme = lightColorScheme(
    primary = FarmerGreen,
    onPrimary = SurfaceWarm,
    primaryContainer = FarmerGreenContainer,
    onPrimaryContainer = FarmerGreenDark,

    secondary = HarvestGold,
    onSecondary = SurfaceWarm,
    secondaryContainer = HarvestGoldContainer,
    onSecondaryContainer = WarningOrange,

    tertiary = SkyAccent,
    onTertiary = SurfaceWarm,

    background = SurfaceWarm,
    onBackground = TextPrimary,

    surface = SurfaceWarm,
    onSurface = TextPrimary,
    surfaceVariant = SurfaceMint,
    onSurfaceVariant = TextSecondary,

    outline = NeutralGray400,
    outlineVariant = NeutralGray200,

    error = ErrorRed,
    onError = SurfaceWarm,
    errorContainer = ErrorRedLight,
    onErrorContainer = ErrorRed,

    inverseSurface = SurfaceDark,
    inverseOnSurface = TextOnDark,
    inversePrimary = FarmerGreenLight,
)

// ─── Dark Color Scheme ─────────────────────────────────────────────────────
private val AgriDarkColorScheme = darkColorScheme(
    primary = FarmerGreenLight,
    onPrimary = FarmerGreenDark,
    primaryContainer = FarmerGreen,
    onPrimaryContainer = FarmerGreenContainer,

    secondary = HarvestGoldLight,
    onSecondary = WarningOrange,
    secondaryContainer = HarvestGold,
    onSecondaryContainer = HarvestGoldContainer,

    tertiary = SkyAccentLight,
    onTertiary = SurfaceDark,

    background = SurfaceDark,
    onBackground = TextOnDark,

    surface = SurfaceDarkVariant,
    onSurface = TextOnDark,
    surfaceVariant = NeutralGray800,
    onSurfaceVariant = NeutralGray300,

    outline = NeutralGray600,
    outlineVariant = NeutralGray700,

    error = ErrorRed,
    onError = SurfaceWarm,
    errorContainer = ErrorRedLight,
    onErrorContainer = ErrorRed,
)

// ─── Theme Composable ──────────────────────────────────────────────────────
@Composable
fun AgriConnectTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    // Dynamic color: uses Android 12+ system wallpaper colors
    dynamicColor: Boolean = false,   // disabled: use our brand colors
    content: @Composable () -> Unit,
) {
    val colorScheme = when {
        dynamicColor && Build.VERSION.SDK_INT >= Build.VERSION_CODES.S -> {
            val context = LocalContext.current
            if (darkTheme) dynamicDarkColorScheme(context) else dynamicLightColorScheme(context)
        }
        darkTheme -> AgriDarkColorScheme
        else -> AgriLightColorScheme
    }

    // Update status bar color
    val view = LocalView.current
    if (!view.isInEditMode) {
        SideEffect {
            val window = (view.context as Activity).window
            window.statusBarColor = colorScheme.primary.toArgb()
            WindowCompat.getInsetsController(window, view).isAppearanceLightStatusBars = !darkTheme
        }
    }

    MaterialTheme(
        colorScheme = colorScheme,
        typography = AgriTypography,
        shapes = AgriShapes,
        content = content,
    )
}
