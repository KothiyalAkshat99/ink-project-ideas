// toko/components/StatusBanner0078.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusBanner0078(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.footer.action", { amount: fmtRp(total) }));
  lines.push(t('toko.empty.help'));
  lines.push(t('toko.footer.action'));
  lines.push(
    tp(
      'toko.count.stores',
      items.length,
    ),
  );
  return lines;
}

