package com.agriconnect.presentation.common

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.slideInVertically
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Visibility
import androidx.compose.material.icons.filled.VisibilityOff
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.agriconnect.presentation.theme.*

/**
 * Styled text field with floating label, error state, and optional icons.
 * Supports password toggle automatically when isPassword = true.
 */
@Composable
fun AgriTextField(
    value: String,
    onValueChange: (String) -> Unit,
    label: String,
    modifier: Modifier = Modifier,
    placeholder: String = "",
    leadingIcon: ImageVector? = null,
    trailingIcon: ImageVector? = null,
    onTrailingIconClick: (() -> Unit)? = null,
    isPassword: Boolean = false,
    error: String? = null,
    singleLine: Boolean = true,
    maxLines: Int = 1,
    keyboardOptions: KeyboardOptions = KeyboardOptions.Default,
    keyboardActions: KeyboardActions = KeyboardActions.Default,
    enabled: Boolean = true,
    readOnly: Boolean = false,
) {
    var passwordVisible by remember { mutableStateOf(false) }

    Column(modifier = modifier) {
        OutlinedTextField(
            value = value,
            onValueChange = onValueChange,
            label = { Text(label) },
            placeholder = if (placeholder.isNotEmpty()) ({ Text(placeholder, color = TextMuted) }) else null,
            leadingIcon = if (leadingIcon != null) ({
                Icon(
                    imageVector = leadingIcon,
                    contentDescription = null,
                    tint = if (error != null) ErrorRed else FarmerGreen,
                )
            }) else null,
            trailingIcon = when {
                isPassword -> ({
                    IconButton(onClick = { passwordVisible = !passwordVisible }) {
                        Icon(
                            imageVector = if (passwordVisible) Icons.Default.Visibility
                                         else Icons.Default.VisibilityOff,
                            contentDescription = if (passwordVisible) "Hide password" else "Show password",
                            tint = TextMuted,
                        )
                    }
                })
                trailingIcon != null -> ({
                    IconButton(onClick = { onTrailingIconClick?.invoke() }) {
                        Icon(trailingIcon, contentDescription = null, tint = TextMuted)
                    }
                })
                else -> null
            },
            visualTransformation = if (isPassword && !passwordVisible)
                PasswordVisualTransformation() else VisualTransformation.None,
            isError = error != null,
            singleLine = singleLine,
            maxLines = if (singleLine) 1 else maxLines,
            keyboardOptions = keyboardOptions,
            keyboardActions = keyboardActions,
            enabled = enabled,
            readOnly = readOnly,
            modifier = Modifier.fillMaxWidth(),
            shape = MaterialTheme.shapes.medium,
            colors = OutlinedTextFieldDefaults.colors(
                focusedBorderColor = FarmerGreen,
                focusedLabelColor = FarmerGreen,
                focusedLeadingIconColor = FarmerGreen,
                unfocusedBorderColor = NeutralGray300,
                unfocusedLabelColor = TextMuted,
                errorBorderColor = ErrorRed,
                errorLabelColor = ErrorRed,
            ),
        )

        // Animated error message
        AnimatedVisibility(
            visible = error != null,
            enter = fadeIn(tween(150)) + slideInVertically(tween(150)),
        ) {
            if (error != null) {
                Text(
                    text = error,
                    color = ErrorRed,
                    fontSize = 12.sp,
                    modifier = Modifier.padding(start = 16.dp, top = 4.dp),
                    fontFamily = NunitoFamily,
                )
            }
        }
    }
}
