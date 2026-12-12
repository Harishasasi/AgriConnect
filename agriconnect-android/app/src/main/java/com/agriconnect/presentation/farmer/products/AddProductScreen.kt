package com.agriconnect.presentation.farmer.products

import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.navigation.NavController
import coil.compose.AsyncImage
import com.agriconnect.presentation.farmer.dashboard.UiState

@Composable
fun AddProductScreen(
    navController: NavController,
    viewModel: AddProductViewModel = hiltViewModel()
) {
    val uploadState by viewModel.uploadState.collectAsState()
    val snackbarHostState = remember { SnackbarHostState() }

    var imageUri by remember { mutableStateOf<Uri?>(null) }
    val launcher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.GetContent()
    ) { uri: Uri? ->
        imageUri = uri
    }

    var name by remember { mutableStateOf("") }
    var price by remember { mutableStateOf("") }
    var stock by remember { mutableStateOf("") }

    LaunchedEffect(uploadState) {
        if (uploadState is UiState.Success) {
            snackbarHostState.showSnackbar("Product uploaded successfully!")
            navController.popBackStack()
        } else if (uploadState is UiState.Error) {
            snackbarHostState.showSnackbar((uploadState as UiState.Error).message)
        }
    }

    Scaffold(
        snackbarHost = { SnackbarHost(snackbarHostState) }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp)
                .verticalScroll(rememberScrollState()),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            Text("Add New Product", style = MaterialTheme.typography.headlineMedium)
            
            // Image Picker
            if (imageUri != null) {
                AsyncImage(
                    model = imageUri,
                    contentDescription = "Selected Image",
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(200.dp)
                        .clip(RoundedCornerShape(12.dp))
                        .background(MaterialTheme.colorScheme.surfaceVariant),
                    contentScale = ContentScale.Crop
                )
            }
            
            Button(
                onClick = { launcher.launch("image/*") }, 
                modifier = Modifier.fillMaxWidth(),
                colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.primaryContainer, contentColor = MaterialTheme.colorScheme.onPrimaryContainer)
            ) {
                Text(if (imageUri == null) "Upload Image" else "Change Image")
            }

            OutlinedTextField(
                value = name, 
                onValueChange = { name = it }, 
                label = { Text("Product Name") }, 
                modifier = Modifier.fillMaxWidth()
            )
            
            OutlinedTextField(
                value = price, 
                onValueChange = { price = it }, 
                label = { Text("Price per Unit (₹)") }, 
                modifier = Modifier.fillMaxWidth()
            )

            OutlinedTextField(
                value = stock, 
                onValueChange = { stock = it }, 
                label = { Text("Stock Available") }, 
                modifier = Modifier.fillMaxWidth()
            )

            Button(
                onClick = { viewModel.uploadProduct(name, price, stock, imageUri) },
                modifier = Modifier.fillMaxWidth().height(50.dp),
                enabled = uploadState !is UiState.Loading
            ) {
                if (uploadState is UiState.Loading) {
                    CircularProgressIndicator(modifier = Modifier.size(24.dp), color = MaterialTheme.colorScheme.onPrimary)
                } else {
                    Text("Upload Product")
                }
            }
            
            Spacer(modifier = Modifier.height(40.dp))
        }
    }
}
