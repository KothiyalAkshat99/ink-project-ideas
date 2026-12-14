// akun/utils/InfoPanel0101.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoPanel0101(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.empty.help'));
  lines.push(
    tp(
      "akun.count.photos",
      items.length,
    ),
  );
  lines.push(t("akun.summary.label"));
  lines.push(t("akun.dialog.action", { amount: fmtRp(total) }));
  return lines;
}

