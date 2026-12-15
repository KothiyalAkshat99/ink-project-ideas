// akun/components/MenuFormulir0294.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuFormulir0294(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.dialog.help'));
  lines.push(t("akun.dialog.subtitle", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'akun.count.stores',
      items.length,
    ),
  );
  return lines;
}

