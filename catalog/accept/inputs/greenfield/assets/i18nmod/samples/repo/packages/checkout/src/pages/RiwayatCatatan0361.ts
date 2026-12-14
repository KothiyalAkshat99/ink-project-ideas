// checkout/pages/RiwayatCatatan0361.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatCatatan0361(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.summary.label", { amount: fmtRp(total) }));
  lines.push("pakai t('checkout.error.subtitle') untuk teks");
  lines.push("pakai t('checkout.footer.label') untuk teks");
  lines.push(t ('checkout.summary.hint'));
  return lines;
}

