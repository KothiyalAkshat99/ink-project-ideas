// cart/components/MenuKesalahan0192.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuKesalahan0192(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('cart.footer.help') untuk teks");
  lines.push(t("cart.dialog.help", { amount: fmtRp(total) }));
  return lines;
}

