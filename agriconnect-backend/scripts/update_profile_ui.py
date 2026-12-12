import os
import re

file_path = r"d:\apps\farmers_ecom\agriconnect-android\app\src\main\java\com\agriconnect\presentation\navigation\ProfileScreens.kt"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Farmer ViewModel loadProfile mapping
content = content.replace('''FarmerProfileData(
                            name = body.name ?: "Farmer",
                            email = body.email ?: "",
                            mobile = body.mobile ?: "",
                            farmName = body.farm_name,
                            village = body.village,
                            district = body.district,
                            state = body.state
                        )''', '''FarmerProfileData(
                            name = body.name ?: "Farmer",
                            email = body.email ?: "",
                            mobile = body.mobile ?: "",
                            farmName = body.farm_name,
                            farmAddress = body.farm_address,
                            village = body.village,
                            district = body.district,
                            state = body.state,
                            pincode = body.pincode
                        )''')

# 2. Farmer updateProfile method
farmer_logout = '''    fun logout(onDone: () -> Unit) {'''
farmer_update = '''    fun updateProfile(updates: Map<String, String>, onDone: () -> Unit = {}) {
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

'''
content = content.replace(farmer_logout, farmer_update + farmer_logout, 1)

# 3. Customer ViewModel loadProfile mapping
content = content.replace('''CustomerProfileData(
                            name = body.name ?: "Customer",
                            email = body.email ?: "",
                            mobile = body.mobile ?: ""
                        )''', '''CustomerProfileData(
                            name = body.name ?: "Customer",
                            email = body.email ?: "",
                            mobile = body.mobile ?: "",
                            address = body.address,
                            pincode = body.pincode
                        )''')

# 4. Customer updateProfile method
content = content.replace(farmer_logout, '''    fun updateProfile(updates: Map<String, String>, onDone: () -> Unit = {}) {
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

''' + farmer_logout, 1) # Only replace the second occurrence because the first is already replaced

# 5. UI Updates
dialog_imports = """
import androidx.compose.material.icons.filled.Edit
import com.agriconnect.presentation.common.AgriTextField
"""
content = content.replace("import androidx.compose.ui.unit.sp", "import androidx.compose.ui.unit.sp" + dialog_imports)

# Farmer Placeholder UI
farmer_placeholder_start = """    val showLogoutDialog = remember { mutableStateOf(false) }"""
farmer_ui_state = """    val showLogoutDialog = remember { mutableStateOf(false) }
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
    }"""
content = content.replace(farmer_placeholder_start, farmer_ui_state, 1)

# Add Edit button for Farmer
farmer_card_row = """                            if (!p.village.isNullOrEmpty() || !p.district.isNullOrEmpty()) {
                                val location = listOfNotNull(p.village, p.district, p.state).joinToString(", ")
                                ProfileInfoRow(Icons.Default.LocationOn, "Location", location)
                            }"""
farmer_edit_btn = farmer_card_row + """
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
                        Text("Edit Profile", color = Color.White, fontWeight = FontWeight.SemiBold)"""
content = content.replace(farmer_card_row, farmer_edit_btn, 1)


# Customer Placeholder UI
customer_placeholder_start = """    val showLogoutDialog = remember { mutableStateOf(false) }"""
customer_ui_state = """    val showLogoutDialog = remember { mutableStateOf(false) }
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
    }"""
# Because I already replaced the first occurrence, I'll find it safely.
idx = content.rfind("    val showLogoutDialog = remember { mutableStateOf(false) }")
content = content[:idx] + customer_ui_state + content[idx + len(customer_placeholder_start):]

# Add Edit button for Customer
customer_card_row = """                            ProfileInfoRow(Icons.Default.Info, "Email", p.email, accentColor = Color(0xFF4CAF50))"""
customer_edit_btn = customer_card_row + """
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
                        Text("Edit Profile", color = Color.White, fontWeight = FontWeight.SemiBold)"""
content = content.replace(customer_card_row, customer_edit_btn, 1)


with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)
print("ProfileScreens.kt updated successfully.")
