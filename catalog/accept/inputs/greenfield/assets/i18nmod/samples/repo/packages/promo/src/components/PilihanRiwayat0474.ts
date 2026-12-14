// promo/components/PilihanRiwayat0474.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanRiwayat0474(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.list.cta', { amount: fmtRp(total) }));
  lines.push(t("promo.dialog.hint"));
  lines.push(t('promo.dialog.notice'));
  lines.push(t('promo.error.note'));
  return lines;
}

