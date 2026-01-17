String currencySymbol(String currencyCode) {
  switch (currencyCode.toUpperCase()) {
    case 'USD':
      return '\$';
    case 'EUR':
      return '€';
    case 'RUB':
      return '₽';
    case 'UZS':
      return 'сум';
    case 'KZT':
      return '₸';
    case 'KGS':
      return 'сом';
    case 'TJS':
      return 'сом';
    case 'AZN':
      return '₼';
    case 'GBP':
      return '£';
    default:
      return currencyCode.toUpperCase();
  }
}

String formatMoney(double amount, String currencyCode, {int fractionDigits = 2}) {
  final symbol = currencySymbol(currencyCode);
  final fixed = amount.toStringAsFixed(fractionDigits);
  // For word-like symbols (e.g. 'сум') show after amount; for sign-like show before.
  final isWord = symbol.length > 1 && !RegExp(r'^[\$\€\₽\₸\₼\£]$').hasMatch(symbol);
  return isWord ? '$fixed $symbol' : '$symbol$fixed';
}

