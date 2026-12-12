package com.agriconnect.presentation.navigation

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Agriculture
import androidx.compose.material.icons.filled.ExitToApp
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.LocationOn
import androidx.compose.material.icons.filled.Person
import androidx.compose.material.icons.filled.Phone
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.material.icons.filled.Edit
import com.agriconnect.presentation.common.AgriTextField

import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.edit
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.agriconnect.data.remote.ApiService
import com.agriconnect.di.DataStoreKeys
import com.agriconnect.presentation.farmer.dashboard.UiState
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

// ─── ViewModels ──────────────────────────────────────────────────────────────

data class FarmerProfileData(
    val name: String,
    val email: String,
    val mobile: String,
    val farmName: String?,
    val farmAddress: String?,
    val village: String?,
    val district: String?,
    val state: String?,
    val pincode: String?
)

data class CustomerProfileData(
    val name: String,
    val email: String,
    val mobile: String,
    val address: String?,
    val pincode: String?
)

@HiltViewModel
class FarmerProfileViewModel @Inject constructor(
    private val apiService: ApiService,
    private val dataStore: DataStore<Preferences>
) : ViewModel() {
    private val _profileState = MutableStateFlow<UiState<FarmerProfileData>>(UiState.Loading)
    val profileState: StateFlow<UiState<FarmerProfileData>> = _profileState.asStateFlow()

    init { loadProfile() }

    fun loadProfile() {
        viewModelScope.launch {
            _profileState.value = UiState.Loading
            try {
                val resp = apiService.getFarmerProfile()
                if (resp.isSuccessful && resp.body() != null) {
                    val body = resp.body()!!
                    _profileState.value = UiState.Success(
                        FarmerProfileData(
                            name = body.name ?: "Farmer",
                            email = body.email ?: "",
                            mobile = body.mobile ?: "",
                            farmName = body.farm_name,
                            farmAddress = body.farm_address,
                            village = body.village,
                            district = body.district,
                            state = body.state,
                            pincode = body.pincode
                        )
                    )
                } else {
                    _profileState.value = UiState.Error("Failed to load profile")
                }
            } catch (e: Exception) {
                _profileState.value = UiState.Error(e.message ?: "Error")
            }
        }
    }

    fun updateProfile(updates: Map<String, String>, onDone: () -> Unit = {}) {
        viewModelScope.launch {
            try {
                val resp = apiService.updateFarmerProfile(updates)
                if (resp.isSuccessful) {
                    loadProfile()
                    onDone()
                }
            } catch (e: Exception) {}
        }
    }

    fun logout(onDone: () -> Unit) {
        viewModelScope.launch {
            dataStore.edit { prefs ->
                prefs.remove(DataStoreKeys.ACCESS_TOKEN)
                prefs.remove(DataStoreKeys.USER_ROLE)
                prefs.remove(DataStoreKeys.USER_ID)
                prefs.remove(DataStoreKeys.USER_NAME)
            }
            onDone()
        }
    }
}

@HiltViewModel
class CustomerProfileViewModel @Inject constructor(
    private val apiService: ApiService,
    private val dataStore: DataStore<Preferences>
) : ViewModel() {
    private val _profileState = MutableStateFlow<UiState<CustomerProfileData>>(UiState.Loading)
    val profileState: StateFlow<UiState<CustomerProfileData>> = _profileState.asStateFlow()

    init { loadProfile() }

    fun loadProfile() {
        viewModelScope.launch {
            _profileState.value = UiState.Loading
            try {
                val resp = apiService.getCustomerProfile()
                if (resp.isSuccessful && resp.body() != null) {
                    val body = resp.body()!!
                    _profileState.value = UiState.Success(
                        CustomerProfileData(
                            name = body.name ?: "Customer",
                            email = body.email ?: "",
                            mobile = body.mobile ?: "",
                            address = body.address,
                            pincode = body.pincode
                        )
                    )
                } else {
                    _profileState.value = UiState.Error("Failed to load profile")
                }
            } catch (e: Exception) {
                _profileState.value = UiState.Error(e.message ?: "Error")
            }
        }
    }

    fun updateProfile(updates: Map<String, String>, onDone: () -> Unit = {}) {
        viewModelScope.launch {
            try {
                val resp = apiService.updateCustomerProfile(updates)
                if (resp.isSuccessful) {
                    loadProfile()
                    onDone()
                }
            } catch (e: Exception) {}
        }
    }

    fun logout(onDone: () -> Unit) {
        viewModelScope.launch {
            dataStore.edit { prefs ->
                prefs.remove(DataStoreKeys.ACCESS_TOKEN)
                prefs.remove(DataStoreKeys.USER_ROLE)
                prefs.remove(DataStoreKeys.USER_ID)
                prefs.remove(DataStoreKeys.USER_NAME)
            }
            onDone()
        }
    }
}

// ─── Farmer Profile ───────────────────────────────────────────────────────────

@Composable
fun FarmerProfilePlaceholder(
    navController: androidx.navigation.NavController,
    viewModel: FarmerProfileViewModel = hiltViewModel()
) {
    val profileState by viewModel.profileState.collectAsState()
    val showLogoutDialog = remember { mutableStateOf(false) }
    val showEditDialog = remember { mutableStateOf(false) }
    
    var editName by remember { mutableStateOf("") }
    var editFarmName by remember { mutableStateOf("") }
    var editFarmAddress by remember { mutableStateOf("") }
    var editVillage by remember { mutableStateOf("") }
    var editPincode by remember { mutableStateOf("") }
    
    if (showEditDialog.value) {
        AlertDialog(
            onDismissRequest = { showEditDialog.value = false },
            title = { Text("Edit Profile", color = Color.White) },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    AgriTextField(value = editName, onValueChange = { editName = it }, label = "Name")
                    AgriTextField(value = editFarmName, onValueChange = { editFarmName = it }, label = "Farm Name")
                    AgriTextField(value = editFarmAddress, onValueChange = { editFarmAddress = it }, label = "Farm Address")
                    AgriTextField(value = editVillage, onValueChange = { editVillage = it }, label = "Village")
                    AgriTextField(value = editPincode, onValueChange = { editPincode = it }, label = "Pincode")
                }
            },
            confirmButton = {
                TextButton(onClick = {
                    showEditDialog.value = false
                    viewModel.updateProfile(mapOf(
                        "name" to editName,
                        "farm_name" to editFarmName,
                        "farm_address" to editFarmAddress,
                        "village" to editVillage,
                        "pincode" to editPincode
                    ))
                }) { Text("Save", color = Color(0xFF4CAF50)) }
            },
            dismissButton = {
                TextButton(onClick = { showEditDialog.value = false }) { Text("Cancel", color = Color.White) }
            },
            containerColor = Color(0xFF1E2E1E)
        )
    }

    if (showLogoutDialog.value) {
        AlertDialog(
            onDismissRequest = { showLogoutDialog.value = false },
            title = { Text("Logout", fontWeight = FontWeight.Bold) },
            text = { Text("Are you sure you want to logout?") },
            confirmButton = {
                TextButton(onClick = {
                    showLogoutDialog.value = false
                    viewModel.logout {
                        navController.navigate(Screen.Landing.route) {
                            popUpTo(Screen.FarmerHome.route) { inclusive = true }
                        }
                    }
                }) {
                    Text("Logout", color = Color(0xFFE53935), fontWeight = FontWeight.Bold)
                }
            },
            dismissButton = {
                TextButton(onClick = { showLogoutDialog.value = false }) {
                    Text("Cancel")
                }
            },
            containerColor = Color(0xFF1E2E1E),
            titleContentColor = Color.White,
            textContentColor = Color(0xFFB0B0B0)
        )
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Brush.verticalGradient(listOf(Color(0xFF0D1B0D), Color(0xFF1A2E1A))))
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Spacer(modifier = Modifier.height(32.dp))

            // Avatar
            Box(
                modifier = Modifier
                    .size(100.dp)
                    .clip(CircleShape)
                    .background(Color(0xFF2E7D32)),
                contentAlignment = Alignment.Center
            ) {
                Text("🌾", fontSize = 48.sp)
            }
            Spacer(modifier = Modifier.height(16.dp))

            when (val state = profileState) {
                is UiState.Success -> {
                    val p = state.data
                    Text(p.name, style = MaterialTheme.typography.headlineMedium.copy(fontWeight = FontWeight.Bold), color = Color.White)
                    Text("Farmer", style = MaterialTheme.typography.bodyLarge, color = Color(0xFF4CAF50))
                    Spacer(modifier = Modifier.height(32.dp))

                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        colors = CardDefaults.cardColors(containerColor = Color(0xFF1E2E1E)),
                        shape = RoundedCornerShape(20.dp)
                    ) {
                        Column(modifier = Modifier.padding(20.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
                            ProfileInfoRow(Icons.Default.Phone, "Mobile", p.mobile)
                            ProfileInfoRow(Icons.Default.Info, "Email", p.email)
                            if (!p.farmName.isNullOrEmpty()) ProfileInfoRow(Icons.Default.Agriculture, "Farm", p.farmName)
                            if (!p.village.isNullOrEmpty() || !p.district.isNullOrEmpty()) {
                                val location = listOfNotNull(p.village, p.district, p.state).joinToString(", ")
                                ProfileInfoRow(Icons.Default.LocationOn, "Location", location)
                            }
                        }
                    }
                    Spacer(modifier = Modifier.height(16.dp))
                    Button(
                        onClick = {
                            editName = p.name
                            editFarmName = p.farmName ?: ""
                            editFarmAddress = p.farmAddress ?: ""
                            editVillage = p.village ?: ""
                            editPincode = p.pincode ?: ""
                            showEditDialog.value = true
                        },
                        modifier = Modifier.fillMaxWidth().height(52.dp),
                        shape = RoundedCornerShape(16.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF2E7D32))
                    ) {
                        Icon(Icons.Default.Edit, contentDescription = null, tint = Color.White)
                        Spacer(modifier = Modifier.width(8.dp))
                        Text("Edit Profile", color = Color.White, fontWeight = FontWeight.SemiBold)
                    }
                }
                is UiState.Loading -> {
                    Spacer(modifier = Modifier.height(16.dp))
                    CircularProgressIndicator(color = Color(0xFF4CAF50))
                }
                is UiState.Error -> {
                    Text("Farmer Profile", style = MaterialTheme.typography.headlineMedium.copy(fontWeight = FontWeight.Bold), color = Color.White)
                    Text(state.message, color = Color(0xFF9E9E9E))
                }
                else -> {}
            }

            Spacer(modifier = Modifier.height(32.dp))

            // Logout Button
            Button(
                onClick = { showLogoutDialog.value = true },
                modifier = Modifier.fillMaxWidth().height(52.dp),
                shape = RoundedCornerShape(16.dp),
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF3A1515))
            ) {
                Icon(Icons.Default.ExitToApp, contentDescription = null, tint = Color(0xFFE53935))
                Spacer(modifier = Modifier.width(8.dp))
                Text("Logout", color = Color(0xFFE53935), fontWeight = FontWeight.SemiBold)
            }
            Spacer(modifier = Modifier.height(80.dp))
        }
    }
}

// ─── Customer Profile ─────────────────────────────────────────────────────────

@Composable
fun CustomerProfilePlaceholder(
    navController: androidx.navigation.NavController,
    viewModel: CustomerProfileViewModel = hiltViewModel()
) {
    val profileState by viewModel.profileState.collectAsState()
    val showLogoutDialog = remember { mutableStateOf(false) }
    val showEditDialog = remember { mutableStateOf(false) }
    
    var editName by remember { mutableStateOf("") }
    var editAddress by remember { mutableStateOf("") }
    var editPincode by remember { mutableStateOf("") }
    
    if (showEditDialog.value) {
        AlertDialog(
            onDismissRequest = { showEditDialog.value = false },
            title = { Text("Edit Profile", color = Color.White) },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    AgriTextField(value = editName, onValueChange = { editName = it }, label = "Name")
                    AgriTextField(value = editAddress, onValueChange = { editAddress = it }, label = "Address")
                    AgriTextField(value = editPincode, onValueChange = { editPincode = it }, label = "Pincode")
                }
            },
            confirmButton = {
                TextButton(onClick = {
                    showEditDialog.value = false
                    viewModel.updateProfile(mapOf(
                        "name" to editName,
                        "address" to editAddress,
                        "pincode" to editPincode
                    ))
                }) { Text("Save", color = Color(0xFF4CAF50)) }
            },
            dismissButton = {
                TextButton(onClick = { showEditDialog.value = false }) { Text("Cancel", color = Color.White) }
            },
            containerColor = Color(0xFF1E2E1E)
        )
    }

    if (showLogoutDialog.value) {
        AlertDialog(
            onDismissRequest = { showLogoutDialog.value = false },
            title = { Text("Logout", fontWeight = FontWeight.Bold) },
            text = { Text("Are you sure you want to logout?") },
            confirmButton = {
                TextButton(onClick = {
                    showLogoutDialog.value = false
                    viewModel.logout {
                        navController.navigate(Screen.Landing.route) {
                            popUpTo(Screen.CustomerHome.route) { inclusive = true }
                        }
                    }
                }) {
                    Text("Logout", color = Color(0xFFE53935), fontWeight = FontWeight.Bold)
                }
            },
            dismissButton = {
                TextButton(onClick = { showLogoutDialog.value = false }) {
                    Text("Cancel")
                }
            },
            containerColor = Color(0xFF1E2E1E),
            titleContentColor = Color.White,
            textContentColor = Color(0xFFB0B0B0)
        )
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Brush.verticalGradient(listOf(Color(0xFF0D1B0D), Color(0xFF1A2E1A))))
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Spacer(modifier = Modifier.height(32.dp))

            Box(
                modifier = Modifier
                    .size(100.dp)
                    .clip(CircleShape)
                    .background(Color(0xFF2E7D32)),
                contentAlignment = Alignment.Center
            ) {
                Text("🌿", fontSize = 48.sp)
            }
            Spacer(modifier = Modifier.height(16.dp))

            when (val state = profileState) {
                is UiState.Success -> {
                    val p = state.data
                    Text(p.name, style = MaterialTheme.typography.headlineMedium.copy(fontWeight = FontWeight.Bold), color = Color.White)
                    Text("Customer", style = MaterialTheme.typography.bodyLarge, color = Color(0xFF4CAF50))
                    Spacer(modifier = Modifier.height(32.dp))

                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        colors = CardDefaults.cardColors(containerColor = Color(0xFF1E2E1E)),
                        shape = RoundedCornerShape(20.dp)
                    ) {
                        Column(modifier = Modifier.padding(20.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
                            ProfileInfoRow(Icons.Default.Phone, "Mobile", p.mobile, accentColor = Color(0xFF4CAF50))
                            ProfileInfoRow(Icons.Default.Info, "Email", p.email, accentColor = Color(0xFF4CAF50))
                            if (!p.address.isNullOrEmpty()) ProfileInfoRow(Icons.Default.LocationOn, "Address", p.address, accentColor = Color(0xFF4CAF50))
                            if (!p.pincode.isNullOrEmpty()) ProfileInfoRow(Icons.Default.LocationOn, "Pincode", p.pincode, accentColor = Color(0xFF4CAF50))
                        }
                    }
                    Spacer(modifier = Modifier.height(16.dp))
                    Button(
                        onClick = {
                            editName = p.name
                            editAddress = p.address ?: ""
                            editPincode = p.pincode ?: ""
                            showEditDialog.value = true
                        },
                        modifier = Modifier.fillMaxWidth().height(52.dp),
                        shape = RoundedCornerShape(16.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF2E7D32))
                    ) {
                        Icon(Icons.Default.Edit, contentDescription = null, tint = Color.White)
                        Spacer(modifier = Modifier.width(8.dp))
                        Text("Edit Profile", color = Color.White, fontWeight = FontWeight.SemiBold)
                    }
                }
                is UiState.Loading -> {
                    Spacer(modifier = Modifier.height(16.dp))
                    CircularProgressIndicator(color = Color(0xFF4CAF50))
                }
                is UiState.Error -> {
                    Text("Customer Profile", style = MaterialTheme.typography.headlineMedium.copy(fontWeight = FontWeight.Bold), color = Color.White)
                }
                else -> {}
            }

            Spacer(modifier = Modifier.height(32.dp))

            Button(
                onClick = { showLogoutDialog.value = true },
                modifier = Modifier.fillMaxWidth().height(52.dp),
                shape = RoundedCornerShape(16.dp),
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF3A1515))
            ) {
                Icon(Icons.Default.ExitToApp, contentDescription = null, tint = Color(0xFFE53935))
                Spacer(modifier = Modifier.width(8.dp))
                Text("Logout", color = Color(0xFFE53935), fontWeight = FontWeight.SemiBold)
            }
            Spacer(modifier = Modifier.height(80.dp))
        }
    }
}

@Composable
private fun ProfileInfoRow(icon: ImageVector, label: String, value: String, accentColor: Color = Color(0xFF4CAF50)) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        Icon(icon, contentDescription = null, tint = accentColor, modifier = Modifier.size(20.dp))
        Spacer(modifier = Modifier.width(12.dp))
        Column {
            Text(label, style = MaterialTheme.typography.labelSmall, color = Color(0xFF9E9E9E))
            Text(value, style = MaterialTheme.typography.bodyMedium.copy(fontWeight = FontWeight.Medium), color = Color.White)
        }
    }
}
