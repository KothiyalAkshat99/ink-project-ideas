// toko/pages/InfoMenu0487.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoMenu0487(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.form.hint"));
  lines.push(t('toko.footer.notice'));
  lines.push(t('toko.header.subtitle', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'toko.count.stores',
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  lines.push(t('toko.empty.notice'));
  lines.push(t ('toko.summary.caption'));
  return lines;
}

