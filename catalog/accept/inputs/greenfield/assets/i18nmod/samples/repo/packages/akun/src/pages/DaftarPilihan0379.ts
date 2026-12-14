// akun/pages/DaftarPilihan0379.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarPilihan0379(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'akun.count.orders',
      items.length,
    ),
  );
  lines.push(t('akun.form.note', { amount: fmtRp(total) }));
  lines.push(t('akun.summary.action', { amount: fmtRp(total) }));
  lines.push(t("akun.form.caption"));
  // TODO: t('akun.header.cta') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  return lines;
}

