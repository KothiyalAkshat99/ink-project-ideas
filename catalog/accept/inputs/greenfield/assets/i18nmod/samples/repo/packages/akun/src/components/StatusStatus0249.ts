// akun/components/StatusStatus0249.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusStatus0249(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.footer.action", { amount: fmtRp(total) }));
  lines.push(t("akun.form.notice"));
  lines.push(t('akun.banner.title'));
  lines.push(
    tp(
      'akun.count.vouchers',
      items.length,
    ),
  );
  lines.push(t ('akun.header.caption'));
  return lines;
}

