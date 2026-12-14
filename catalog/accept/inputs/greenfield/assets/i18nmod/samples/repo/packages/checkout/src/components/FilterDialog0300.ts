// checkout/components/FilterDialog0300.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterDialog0300(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.error.caption'));
  lines.push(t("checkout.footer.note"));
  lines.push("pakai t('checkout.banner.hint') untuk teks");
  lines.push(t('checkout.empty.notice'));
  return lines;
}

