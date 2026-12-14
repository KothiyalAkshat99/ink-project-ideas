// akun/components/InfoKesalahan0234.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoKesalahan0234(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.empty.note', { amount: fmtRp(total) }));
  lines.push(tp('akun.count.vouchers', items.length));
  lines.push(t('akun.list.caption', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t("akun.form.cta", { amount: fmtRp(total) }));
  lines.push(
    tp(
      "akun.count.photos",
      items.length,
    ),
  );
  return lines;
}

