package com.agriconnect.presentation.auth

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.navigation.NavController
import com.agriconnect.presentation.navigation.Screen

import androidx.compose.ui.text.font.FontWeight
import com.agriconnect.presentation.common.AgriTextField
import com.agriconnect.presentation.common.AgriButton
import com.agriconnect.presentation.theme.Dimens

@Composable
fun LoginScreen(navController: NavController, viewModel: AuthViewModel = hiltViewModel()) {
    var identifier by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }
    var selectedRole by remember { mutableStateOf("customer") } // default to customer
    
    val loginState by viewModel.loginState.collectAsState()
    val snackbarHostState = remember { SnackbarHostState() }

    // Handle success / error states
    LaunchedEffect(loginState) {
        when (val state = loginState) {
            is UiState.Success -> {
                navController.navigate(
                    if (selectedRole == "farmer") Screen.FarmerHome.route else Screen.CustomerHome.route
                ) {
                    popUpTo(Screen.Landing.route) { inclusive = true }
                }
            }
            is UiState.Error -> {
                snackbarHostState.showSnackbar(state.message)
            }
            else -> {}
        }
    }

    Scaffold(
        snackbarHost = { SnackbarHost(snackbarHostState) }
    ) { innerPadding ->
        Box(
            modifier = Modifier
                .fillMaxSize()
                .background(MaterialTheme.colorScheme.background)
                .padding(innerPadding)
                .padding(24.dp)
        ) {
            Column(
                modifier = Modifier.fillMaxSize(),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.Center
            ) {
                Text(
                    text = "Welcome Back", 
                    style = MaterialTheme.typography.displaySmall.copy(fontWeight = FontWeight.Bold),
                    color = MaterialTheme.colorScheme.primary
                )
                Spacer(modifier = Modifier.height(32.dp))

                // Role tab selector — only Customer and Farmer (Admin uses web app)
                TabRow(
                    selectedTabIndex = if (selectedRole == "customer") 0 else 1,
                    containerColor = Color.Transparent,
                    contentColor = MaterialTheme.colorScheme.primary
                ) {
                    Tab(
                        selected = selectedRole == "customer",
                        onClick = { selectedRole = "customer" },
                        selectedContentColor = MaterialTheme.colorScheme.primary,
                        unselectedContentColor = Color.Gray
                    ) {
                        Text(
                            "Customer",
                            modifier = Modifier.padding(vertical = 16.dp),
                            fontWeight = if (selectedRole == "customer") FontWeight.Bold else FontWeight.Medium,
                            maxLines = 1
                        )
                    }
                    Tab(
                        selected = selectedRole == "farmer",
                        onClick = { selectedRole = "farmer" },
                        selectedContentColor = MaterialTheme.colorScheme.primary,
                        unselectedContentColor = Color.Gray
                    ) {
                        Text(
                            "Farmer",
                            modifier = Modifier.padding(vertical = 16.dp),
                            fontWeight = if (selectedRole == "farmer") FontWeight.Bold else FontWeight.Medium,
                            maxLines = 1
                        )
                    }
                }

                Spacer(modifier = Modifier.height(32.dp))

                // Glassmorphism Form Container
                Card(
                    modifier = Modifier.fillMaxWidth().shadow(12.dp, RoundedCornerShape(24.dp)),
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                    shape = RoundedCornerShape(24.dp)
                ) {
                    Column(modifier = Modifier.padding(24.dp)) {
                        AgriTextField(
                            value = identifier,
                            onValueChange = { identifier = it },
                            label = "Email or Mobile",
                            modifier = Modifier.fillMaxWidth()
                        )
                        Spacer(modifier = Modifier.height(16.dp))
                        AgriTextField(
                            value = password,
                            onValueChange = { password = it },
                            label = "Password",
                            isPassword = true,
                            modifier = Modifier.fillMaxWidth()
                        )
                        
                        TextButton(onClick = { /* Navigate to forgot password */ }, modifier = Modifier.align(Alignment.End)) {
                            Text("Forgot Password?", color = MaterialTheme.colorScheme.primary, fontWeight = FontWeight.SemiBold)
                        }
                    }
                }

                Spacer(modifier = Modifier.height(40.dp))

                // Glowing Login Button
                AgriButton(
                    text = "Login",
                    onClick = { viewModel.login(identifier, password, selectedRole) },
                    isLoading = loginState is UiState.Loading,
                    modifier = Modifier.fillMaxWidth()
                )
            }
        }
    }
}

