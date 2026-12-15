// akun/components/KartuFormulir0210.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuFormulir0210(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.banner.label', { amount: fmtRp(total) }));
  lines.push(t("akun.form.subtitle"));
  lines.push(t('akun.error.hint'));
  lines.push(t ('akun.error.caption'));
  lines.push(
    tp(
      'akun.count.items',
      items.length,
    ),
  );
  lines.push(t('akun.header.label'));
  return lines;
}

