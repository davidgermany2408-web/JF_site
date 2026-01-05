import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/auth_provider.dart';
import '../providers/user_provider.dart';
import '../providers/project_provider.dart';
import '../widgets/loading_animation.dart';
import 'login_screen.dart';
import 'edit_profile_screen.dart';
import 'my_projects_screen.dart';

class ProfileScreen extends StatefulWidget {
  const ProfileScreen({super.key});

  @override
  State<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends State<ProfileScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final authProvider = context.read<AuthProvider>();
      if (authProvider.isAuthenticated && authProvider.token != null) {
        context.read<UserProvider>().loadProfile(authProvider.token!);
        // Загружаем проекты пользователя при открытии профиля
        context.read<ProjectProvider>().loadMyProjects(authProvider.token!);
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Профиль'),
      ),
      body: SafeArea(
        child: Consumer2<AuthProvider, UserProvider>(
        builder: (context, authProvider, userProvider, child) {
            if (!authProvider.isAuthenticated) {
            return Center(
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                  const Text('Необходима авторизация'),
                    const SizedBox(height: 16),
                  ElevatedButton(
                        onPressed: () {
                      Navigator.pushReplacement(
                        context,
                        MaterialPageRoute(builder: (context) => const LoginScreen()),
                      );
                        },
                    child: const Text('Войти'),
                    ),
                  ],
              ),
            );
          }

          final user = userProvider.currentUser ?? authProvider.user;

          if (user == null) {
            return const Center(
              child: LoadingAnimation(message: 'Загрузка профиля...'),
            );
          }

          return SingleChildScrollView(
            child: Column(
              children: [
                const SizedBox(height: 24),
                // Красивый аватар с градиентной рамкой
                Container(
                  padding: const EdgeInsets.all(4),
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    gradient: const LinearGradient(
                      colors: [Color(0xFF33F0FA), Color(0xFF003650)],
                      ),
                  ),
                  child: CircleAvatar(
                        radius: 50,
                    backgroundImage: user.avatarUrl != null
                        ? NetworkImage(user.avatarUrl!)
                            : null,
                    backgroundColor: const Color(0xFF33F0FA),
                    child: user.avatarUrl == null
                        ? Text(
                            user.name.isNotEmpty ? user.name[0].toUpperCase() : 'U',
                            style: const TextStyle(
                              fontSize: 40,
                              fontWeight: FontWeight.bold,
                                color: Colors.white,
                            ),
                              )
                            : null,
                  ),
                ),
                const SizedBox(height: 16),
                Text(
                  user.name,
                  style: const TextStyle(
                    fontSize: 24,
                        fontWeight: FontWeight.bold,
                      ),
                ),
                if (user.email.isNotEmpty) ...[
                const SizedBox(height: 8),
                Text(
                  user.email,
                    style: TextStyle(color: Colors.grey[600]),
                  ),
                ],
                if (user.phone != null && user.phone!.isNotEmpty) ...[
                  const SizedBox(height: 8),
                  Text(
                    user.phone!,
                    style: TextStyle(color: Colors.grey[600]),
                  ),
                ],
                const SizedBox(height: 32),
                ListTile(
                  leading: const Icon(Icons.edit),
                  title: const Text('Редактировать профиль'),
                  onTap: () {
                    Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (context) => const EditProfileScreen(),
                      ),
                    );
                  },
                ),
                ListTile(
                  leading: const Icon(Icons.folder),
                  title: const Text('Мои проекты'),
                  onTap: () {
                    Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (context) => const MyProjectsScreen(),
                      ),
                    );
                  },
                ),
                if (user.bio != null && user.bio!.isNotEmpty)
                  Padding(
                    padding: const EdgeInsets.all(16),
                    child: Card(
                      child: Padding(
                        padding: const EdgeInsets.all(16),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            const Text(
                              'О себе',
                              style: TextStyle(
                                fontSize: 18,
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                            const SizedBox(height: 8),
                            Text(user.bio!),
                          ],
                      ),
                      ),
                    ),
                ),
                const SizedBox(height: 32),
                ElevatedButton(
                  onPressed: () async {
                    await authProvider.logout();
                    if (mounted) {
                      Navigator.pushReplacement(
                      context,
                        MaterialPageRoute(builder: (context) => const LoginScreen()),
                    );
                    }
                  },
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.red,
                    foregroundColor: Colors.white,
                  ),
                  child: const Text('Выйти'),
                ),
                const SizedBox(height: 32),
              ],
            ),
          );
        },
      ),
      ),
    );
  }
}

