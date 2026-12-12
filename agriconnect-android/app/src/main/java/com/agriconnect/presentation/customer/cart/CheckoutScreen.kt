package com.agriconnect.presentation.customer.cart

import android.app.Activity
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.navigation.NavController
import com.agriconnect.presentation.navigation.Screen
import com.agriconnect.data.remote.dto.RazorpayOrderDto
import com.agriconnect.presentation.farmer.dashboard.UiState
// import com.razorpay.Checkout // Requires Razorpay SDK in build.gradle
// import org.json.JSONObject

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun CheckoutScreen(
    navController: NavController,
    viewModel: CheckoutViewModel = hiltViewModel()
) {
    val orderState by viewModel.orderState.collectAsState()
    val verifyState by viewModel.verifyState.collectAsState()
    val context = LocalContext.current
    
    var address by remember { mutableStateOf("123 Farm Lane, Pune") }
    var notes by remember { mutableStateOf("") }

    // Navigation trigger on verify success
    LaunchedEffect(verifyState) {
        if (verifyState is UiState.Success) {
            android.widget.Toast.makeText(context, "Order Placed Successfully!", android.widget.Toast.LENGTH_LONG).show()
            navController.navigate(Screen.CustomerHome.route) {
                popUpTo(0) { inclusive = true }
            }
        }
    }

    // Launch Razorpay when order is created successfully
    LaunchedEffect(orderState) {
        if (orderState is UiState.Success) {
            val orderData = (orderState as UiState.Success).data
            launchRazorpayStub(context as Activity, orderData, viewModel)
        }
    }

    Scaffold(
        topBar = { TopAppBar(title = { Text("Checkout") }) },
        bottomBar = {
            Button(
                onClick = { viewModel.placeOrder(address, notes) },
                modifier = Modifier.fillMaxWidth().padding(16.dp).height(56.dp),
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF4CAF50)),
                shape = RoundedCornerShape(12.dp)
            ) {
                if (orderState is UiState.Loading) {
                    CircularProgressIndicator(color = Color.White)
                } else {
                    Text("Place Order & Pay", fontSize = 16.sp, fontWeight = FontWeight.Bold)
                }
            }
        }
    ) { padding ->
        LazyColumn(
            modifier = Modifier.fillMaxSize().padding(padding).padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            item {
                Text("Delivery Address", fontWeight = FontWeight.Bold, fontSize = 18.sp)
                Spacer(modifier = Modifier.height(8.dp))
                OutlinedTextField(
                    value = address,
                    onValueChange = { address = it },
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(12.dp)
                )
            }
            
            item {
                Text("Delivery Notes (Optional)", fontWeight = FontWeight.Bold, fontSize = 18.sp)
                Spacer(modifier = Modifier.height(8.dp))
                OutlinedTextField(
                    value = notes,
                    onValueChange = { notes = it },
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(12.dp)
                )
            }
            
            item {
                Text("Payment Method", fontWeight = FontWeight.Bold, fontSize = 18.sp)
                Spacer(modifier = Modifier.height(8.dp))
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    colors = CardDefaults.cardColors(containerColor = Color.White),
                    elevation = CardDefaults.cardElevation(2.dp)
                ) {
                    Row(modifier = Modifier.padding(16.dp)) {
                        RadioButton(selected = true, onClick = {})
                        Spacer(modifier = Modifier.width(8.dp))
                        Text("Online Payment (Razorpay)", modifier = Modifier.padding(top = 12.dp))
                    }
                }
            }
        }
    }
}

// Stub function - In real app, you would initialize Razorpay Checkout here
fun launchRazorpayStub(activity: Activity, orderData: RazorpayOrderDto, viewModel: CheckoutViewModel) {
    /*
    val checkout = Checkout()
    checkout.setKeyID(orderData.keyId)
    val options = JSONObject().apply {
        put("name", "AgriConnect")
        put("description", "Fresh Farm Produce")
        put("image", "https://yourlogo.png")
        put("order_id", orderData.razorpayOrderId)
        put("amount", orderData.amountPaise)
        put("currency", orderData.currency)
        put("prefill", JSONObject().apply {
            put("name", orderData.prefill["name"])
            put("email", orderData.prefill["email"])
            put("contact", orderData.prefill["contact"])
        })
        put("theme", JSONObject().put("color", "#4CAF50"))
    }
    checkout.open(activity, options)
    */
    
    // Auto-mocking success for demo without actual SDK installed
    // Simulate Razorpay returning success signature:
    viewModel.verifyPayment(
        razorpayOrderId = orderData.razorpayOrderId,
        razorpayPaymentId = "pay_mock_${System.currentTimeMillis()}",
        signature = "mocked_valid_signature_for_testing"
    )
}
