import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/auth_provider.dart';
import '../providers/project_provider.dart';
import '../theme/app_theme.dart';
import 'feed_screen.dart';
import 'search_screen.dart';
import 'create_project_screen.dart';
import 'profile_screen.dart';
import 'login_screen.dart';

class MainScreen extends StatefulWidget {
  const MainScreen({super.key});

  @override
  State<MainScreen> createState() => _MainScreenState();
}

class _MainScreenState extends State<MainScreen> {
  int _currentIndex = 0;
  final GlobalKey<FeedScreenState> _feedScreenKey = GlobalKey<FeedScreenState>();

  final List<Widget> _screens = [];

  @override
  void initState() {
    super.initState();
    _screens.addAll([
      FeedScreen(key: _feedScreenKey),
      const SearchScreen(),
      const CreateProjectScreen(),
      const ProfileScreen(),
    ]);
  }

  @override
  Widget build(BuildContext context) {
    return Consumer2<AuthProvider, ProjectProvider>(
      builder: (context, authProvider, projectProvider, child) {
        // Если пользователь не авторизован, показываем экран входа
        if (!authProvider.isAuthenticated) {
          return const LoginScreen();
        }

        // Загружаем проекты пользователя при входе
        if (authProvider.isAuthenticated && 
            authProvider.token != null && 
            projectProvider.myProjects.isEmpty &&
            !projectProvider.isLoading) {
          WidgetsBinding.instance.addPostFrameCallback((_) {
            projectProvider.loadMyProjects(authProvider.token!);
          });
        }

        return PopScope(
          canPop: false, // Предотвращаем выход из приложения при нажатии кнопки назад
          onPopInvoked: (didPop) async {
            if (didPop) return;
            // Показываем диалог подтверждения выхода
            final shouldExit = await showDialog<bool>(
              context: context,
              builder: (context) => AlertDialog(
                title: const Text('Выход из приложения'),
                content: const Text('Вы действительно хотите выйти из приложения?'),
                actions: [
                  TextButton(
                    onPressed: () => Navigator.of(context).pop(false),
                    child: const Text('Отмена'),
                  ),
                  TextButton(
                    onPressed: () => Navigator.of(context).pop(true),
                    child: const Text('Выйти'),
                  ),
                ],
              ),
            );
            if (shouldExit == true && context.mounted) {
              // Выходим из приложения только если пользователь подтвердил
              // НЕ выходим из аккаунта!
            }
          },
          child: Scaffold(
            body: IndexedStack(
              index: _currentIndex,
              children: _screens,
            ),
            bottomNavigationBar: SafeArea(
            top: false,
            child: Container(
              decoration: BoxDecoration(
                boxShadow: [
                  BoxShadow(
                    color: Colors.black.withOpacity(0.1),
                    blurRadius: 10,
                    offset: const Offset(0, -2),
                  ),
                ],
              ),
              child: BottomNavigationBar(
                type: BottomNavigationBarType.fixed,
                currentIndex: _currentIndex,
                onTap: (index) {
                  // Останавливаем видео при переключении страниц
                  if (_currentIndex == 0 && index != 0) {
                    _feedScreenKey.currentState?.pauseAllVideos();
                  }
                  setState(() {
                    _currentIndex = index;
                  });
                },
                selectedItemColor: AppTheme.primaryCyan,
                unselectedItemColor: Colors.grey,
                selectedFontSize: 12,
                unselectedFontSize: 12,
                iconSize: 26,
                elevation: 0,
                items: const [
                  BottomNavigationBarItem(
                    icon: Icon(Icons.home_outlined),
                    activeIcon: Icon(Icons.home),
                    label: '',
                  ),
                  BottomNavigationBarItem(
                    icon: Icon(Icons.search_outlined),
                    activeIcon: Icon(Icons.search),
                    label: '',
                  ),
                  BottomNavigationBarItem(
                    icon: Icon(Icons.add_circle_outline),
                    activeIcon: Icon(Icons.add_circle),
                    label: '',
                  ),
                  BottomNavigationBarItem(
                    icon: Icon(Icons.person_outline),
                    activeIcon: Icon(Icons.person),
                    label: '',
                  ),
                ],
              ),
            ),
          ),
          ),
        );
      },
    );
  }
}
