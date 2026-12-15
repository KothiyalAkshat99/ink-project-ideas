// akun/components/KesalahanCatatan0411.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanCatatan0411(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'akun.count.stores',
      items.length,
    ),
  );
  lines.push(t('akun.banner.subtitle'));
  lines.push(t("akun.form.cta"));
  lines.push(t('akun.summary.help', { amount: fmtRp(total) }));
  lines.push(t('akun.summary.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

