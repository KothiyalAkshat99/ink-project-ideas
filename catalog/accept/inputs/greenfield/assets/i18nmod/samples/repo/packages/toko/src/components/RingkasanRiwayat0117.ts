// toko/components/RingkasanRiwayat0117.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanRiwayat0117(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('toko.summary.label'));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.list.title'));
  lines.push(t("toko.empty.notice", { amount: fmtRp(total) }));
  lines.push(t('toko.form.note', { amount: fmtRp(total) }));
  lines.push(t('toko.footer.title'));
  return lines;
}

