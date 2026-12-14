// akun/pages/InfoPilihan0268.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoPilihan0268(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('errors.payment.' + status));
  lines.push(t('akun.empty.caption'));
  lines.push(
    tp(
      'akun.count.stores',
      items.length,
    ),
  );
  // TODO: t('akun.empty.notice') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t ('akun.dialog.action'));
  lines.push(t('akun.footer.hint', { amount: fmtRp(total) }));
  return lines;
}

