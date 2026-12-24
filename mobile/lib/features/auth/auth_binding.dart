import 'package:get/get.dart';

import '../../data/repositories/auth_repository.dart';
import '../../data/services/auth_service.dart';
import 'auth_model.dart';

class AuthBinding extends Bindings {
  @override
  void dependencies() {
    Get.put(AuthViewModel(AuthService(), AuthRepository()), permanent: true);
  }
}
